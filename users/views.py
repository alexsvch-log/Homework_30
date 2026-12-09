from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

from users.models import Payment, User
from users.permissions import IsSelf
from users.serializers import PaymentSerializer, UserPublicSerializer, UserSerializer

from users.services import (
    create_stripe_price,
    create_stripe_product,
    create_stripe_session,
    retrieve_stripe_session,
)


class UserCreateAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


class UserListAPIView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserPublicSerializer


class UserRetrieveAPIView(generics.RetrieveAPIView):
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.user.pk == self.kwargs.get("pk"):
            return UserSerializer
        return UserPublicSerializer


class UserUpdateAPIView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsSelf]


class UserDestroyAPIView(generics.DestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsSelf]


class PaymentListAPIView(generics.ListAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ("paid_course", "paid_lesson", "payment_method")
    ordering_fields = ("payment_date",)


class PaymentCreateAPIView(generics.CreateAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer

    def perform_create(self, serializer):
        payment = serializer.save(user=self.request.user)
        if payment.payment_method == "transfer":
            if payment.paid_course:
                product_name = payment.paid_course.title
            elif payment.paid_lesson:
                product_name = payment.paid_lesson.title
            else:
                product_name = "Оплата обучения"

            product_id = create_stripe_product(product_name)
            price_id = create_stripe_price(payment.amount, product_id)
            session_id, payment_link = create_stripe_session(price_id)

            payment.session_id = session_id
            payment.payment_link = payment_link
            payment.save()


class PaymentStatusAPIView(APIView):
    @extend_schema(
        summary="Проверка статуса платежа в Stripe",
        responses={200: PaymentSerializer},
    )
    def get(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk, user=request.user)
        if not payment.session_id:
            return Response(
                {"detail": "Для данного платежа не создана сессия Stripe."},
                status=400,
            )

        payment_status = retrieve_stripe_session(payment.session_id)
        payment.payment_status = payment_status
        payment.save()

        serializer = PaymentSerializer(payment)
        return Response(serializer.data)
