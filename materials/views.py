from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import generics, viewsets
from rest_framework.permissions import IsAuthenticated
from datetime import timedelta

from django.utils import timezone
from materials.tasks import send_course_update_email

from materials.models import Course, Lesson, Subscription
from materials.paginators import MaterialsPagination
from materials.serializers import CourseSerializer, LessonSerializer
from users.permissions import IsModer, IsOwner
from drf_spectacular.utils import extend_schema
from rest_framework import serializers as drf_serializers


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = MaterialsPagination

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name="moders").exists():
            # Добавляем принудительную сортировку, что бы избежать предупреждений и засорения экрана
            return Course.objects.all().order_by("id")
        return Course.objects.filter(owner=user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def get_permissions(self):
        if self.action == "create":
            self.permission_classes = [IsAuthenticated, ~IsModer]
        elif self.action in ["update", "partial_update", "retrieve"]:
            self.permission_classes = [IsAuthenticated, IsModer | IsOwner]
        elif self.action == "destroy":
            self.permission_classes = [IsAuthenticated, ~IsModer, IsOwner]
        return [permission() for permission in self.permission_classes]

    def perform_update(self, serializer):
        previous_updated_at = serializer.instance.updated_at
        course = serializer.save()
        if timezone.now() - previous_updated_at > timedelta(hours=4):
            send_course_update_email.delay(course.id)


class LessonCreateAPIView(generics.CreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer]

    def perform_create(self, serializer):
        lesson = serializer.save(owner=self.request.user)
        course = lesson.course
        if timezone.now() - course.updated_at > timedelta(hours=4):
            send_course_update_email.delay(course.id)
        course.save(update_fields=["updated_at"])


class LessonListAPIView(generics.ListAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = MaterialsPagination

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name="moders").exists():
            # Добавляем принудительную сортировку, что бы избежать предупреждений и засорения экрана
            return Lesson.objects.all().order_by("id")
        return Lesson.objects.filter(owner=user).order_by("id")


class LessonRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsModer | IsOwner]


class LessonUpdateAPIView(generics.UpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsModer | IsOwner]

    def perform_update(self, serializer):
        lesson = serializer.save()
        course = lesson.course
        if timezone.now() - course.updated_at > timedelta(hours=4):
            send_course_update_email.delay(course.id)
        course.save(update_fields=["updated_at"])


class LessonDestroyAPIView(generics.DestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, ~IsModer, IsOwner]


class SubscriptionRequestSerializer(drf_serializers.Serializer):
    course_id = drf_serializers.IntegerField(help_text="ID курса для подписки/отписки")


class SubscriptionResponseSerializer(drf_serializers.Serializer):
    message = drf_serializers.CharField()


class SubscriptionAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Управление подпиской на курс",
        description="Добавляет подписку на курс, если её нет, или удаляет, если она уже оформлена.",
        request=SubscriptionRequestSerializer,
        responses={200: SubscriptionResponseSerializer},
    )
    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get("course_id")
        course_item = get_object_or_404(Course, id=course_id)

        subs_item = Subscription.objects.filter(user=user, course=course_item)

        if subs_item.exists():
            subs_item.delete()
            message = "Подписка удалена"
        else:
            Subscription.objects.create(user=user, course=course_item)
            message = "Подписка добавлена"

        return Response({"message": message})
