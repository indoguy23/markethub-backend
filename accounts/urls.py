from django.urls import path
from .views import (
    UserRegistrationView,
    CurrentUserView,
    UserProfileView,
    ChangePasswordView,
)

from rest_framework_simplejwt.views import ( TokenObtainPairView, TokenRefreshView )


urlpatterns = [
    path("register/", UserRegistrationView.as_view(), name="user-register"),

    # User login
    path("login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),

    # Refresh access token
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Current authenticated user
    path("me/", CurrentUserView.as_view(), name="current-user"),

    # User profile
    path("profile/", UserProfileView.as_view(), name="user-profile"),

    # Change password
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
]
