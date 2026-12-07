from rest_framework.views import APIView
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    ChangePasswordSerializer,
    CurrentUserResponseSerializer,
    UserProfileResponseSerializer,
    MessageResponseSerializer,
)

from .models import UserProfile
from drf_spectacular.utils import extend_schema


class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response(
            {
                "message": "User registered successfully.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "phone_number": user.profile.phone_number,
                    "role": user.profile.role,
                }
            },
            status = status.HTTP_201_CREATED
        )

class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Get current authenticated user",
        description="Returns the details of the currently authenticated user.",
        responses={200: CurrentUserResponseSerializer},
    )

    def get(self, request):
        user = request.user

        if user.is_superuser or user.is_staff:
            role = "admin"
            phone_number = ""
        else:
            try:
                profile = user.profile
                role = profile.role
                phone_number = profile.phone_number
            except UserProfile.DoesNotExist:
                role = "customer"
                phone_number = ""

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "phone_number": phone_number,
                "role": role,
            }
        )

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Get user profile",
        responses={
            200: UserProfileSerializer,
            404: MessageResponseSerializer,
        },
    )

    def get(self, request):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {"message": "User profile not found."},
                status = status.HTTP_404_NOT_FOUND
            )

        serializer = UserProfileSerializer(profile)

        return Response(serializer.data, status = status.HTTP_200_OK)


    @extend_schema(
        summary="Update user profile",
        request=UserProfileSerializer,
        responses={
            200: UserProfileResponseSerializer,
            404: MessageResponseSerializer,
        },
    )
    @transaction.atomic
    def put(self, request):
        return self.update_profile(request, partial=False)

    @extend_schema(
        summary="Partially update user profile",
        request=UserProfileSerializer,
        responses={
            200: UserProfileResponseSerializer,
            404: MessageResponseSerializer,
        },
    )
    @transaction.atomic
    def patch(self, request):
        return self.update_profile(request, partial=True)

    def update_profile(self, request, partial):
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {"message": "User profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserProfileSerializer(
            profile,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception = True)
        serializer.save()

        return Response(
            {
                "message": "Profile updated successfully.",
                "profile": serializer.data
            },
            status=status.HTTP_200_OK
        )


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Change password",
        description="Changes the authenticated user's password after validating the current password.",
        request=ChangePasswordSerializer,
        responses={
            200: MessageResponseSerializer,
        },
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        new_password = serializer.validated_data["new_password"]

        validate_password(new_password, user=request.user)

        request.user.set_password(new_password)
        request.user.save(update_fields=["password"])

        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK
        )
