from django.urls import path

from users.apps import UsersConfig
from users.views import UserUpdateAPIView, UserRetrieveUpdateAPIView, PaymentListAPIView

app_name = UsersConfig.name

urlpatterns = [
    path("<int:pk>/", UserRetrieveUpdateAPIView.as_view(), name="user_detail"),
    path("update/<int:pk>/", UserUpdateAPIView.as_view(), name="user_update"),
    path("payments/", PaymentListAPIView.as_view(), name="payment_list"),
]
