from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from materials.models import Course, Lesson, Subscription
from users.models import User


class LessonTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(email="owner@example.com")
        self.other_user = User.objects.create(email="other@example.com")
        self.moder_user = User.objects.create(email="moder@example.com")

        moder_group = Group.objects.create(name="moders")
        self.moder_user.groups.add(moder_group)

        self.course = Course.objects.create(
            title="Тестовый курс",
            description="Описание курса",
            owner=self.user,
        )
        self.lesson = Lesson.objects.create(
            title="Тестовый урок",
            description="Описание урока",
            video_url="https://youtube.com",
            course=self.course,
            owner=self.user,
        )

    def test_lesson_create(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_create")
        data = {
            "title": "Новый урок",
            "description": "Описание нового урока",
            "video_url": "https://youtube.com",
            "course": self.course.id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)
        self.assertEqual(response.data["owner"], self.user.id)

    def test_lesson_create_invalid_url(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_create")
        data = {
            "title": "Урок с плохой ссылкой",
            "video_url": "https://rutube.ru",
            "course": self.course.id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("video_url", response.data)

    def test_lesson_create_by_moder_forbidden(self):
        self.client.force_authenticate(user=self.moder_user)
        url = reverse("materials:lesson_create")
        data = {
            "title": "Урок от модератора",
            "course": self.course.id,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_lesson_list(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

    def test_lesson_list_other_user_empty(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("materials:lesson_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_lesson_retrieve(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_detail", args=(self.lesson.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], self.lesson.title)

    def test_lesson_retrieve_other_user_forbidden(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse("materials:lesson_detail", args=(self.lesson.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_lesson_update_by_owner(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_update", args=(self.lesson.id,))
        response = self.client.patch(url, {"title": "Обновленный урок"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Обновленный урок")

    def test_lesson_update_by_moder(self):
        self.client.force_authenticate(user=self.moder_user)
        url = reverse("materials:lesson_update", args=(self.lesson.id,))
        response = self.client.patch(url, {"title": "Правка модератора"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Правка модератора")

    def test_lesson_delete_forbidden_for_moder_and_other(self):
        url = reverse("materials:lesson_delete", args=(self.lesson.id,))

        self.client.force_authenticate(user=self.moder_user)
        response_moder = self.client.delete(url)
        self.assertEqual(response_moder.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.other_user)
        response_other = self.client.delete(url)
        self.assertEqual(response_other.status_code, status.HTTP_403_FORBIDDEN)

    def test_lesson_delete_by_owner(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:lesson_delete", args=(self.lesson.id,))
        response_owner = self.client.delete(url)
        self.assertEqual(response_owner.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Lesson.objects.count(), 0)


class SubscriptionTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(email="sub_user@example.com")
        self.course = Course.objects.create(
            title="Курс для подписки",
            owner=self.user,
        )

    def test_subscription_toggle(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("materials:subscriptions")
        course_url = reverse("materials:courses-detail", args=(self.course.id,))

        response_add = self.client.post(url, {"course_id": self.course.id})
        self.assertEqual(response_add.status_code, status.HTTP_200_OK)
        self.assertEqual(response_add.data["message"], "Подписка добавлена")
        self.assertTrue(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )

        course_response = self.client.get(course_url)
        self.assertTrue(course_response.data["is_subscribed"])

        response_remove = self.client.post(url, {"course_id": self.course.id})
        self.assertEqual(response_remove.status_code, status.HTTP_200_OK)
        self.assertEqual(response_remove.data["message"], "Подписка удалена")
        self.assertFalse(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )
