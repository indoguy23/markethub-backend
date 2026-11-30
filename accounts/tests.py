
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import UserProfile
from .permissions import IsCustomer, IsSeller, IsAdmin


class AuthenticationAPITests(APITestCase):

    def setUp(self):
        # API URLs
        self.register_url = reverse("user-register")
        self.login_url = reverse("token_obtain_pair")
        self.refresh_url = reverse("token_refresh")
        self.me_url = reverse("current-user")

        # Create test user
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="TestPassword@123"
        )

        # Create associated user profile
        self.profile = UserProfile.objects.create(
            user=self.user,
            role=UserProfile.Role.CUSTOMER,
            phone_number="9876543210"
        )

    # -------------------------------
    # User Registration Tests
    # -------------------------------

    def test_user_registration(self):
        data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "NewPassword@123",
            "phone_number": "9876543211",
            "role": "customer"
        }

        response = self.client.post(
            self.register_url,
            data
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        new_user = User.objects.get(username="newuser")

        self.assertTrue(
            new_user.check_password("NewPassword@123")
        )

        self.assertTrue(
            UserProfile.objects.filter(user=new_user).exists()
        )

    # -------------------------------
    # User Login Tests
    # -------------------------------

    def test_user_login(self):
        data = {
            "username": "testuser",
            "password": "TestPassword@123"
        }

        response = self.client.post(
            self.login_url,
            data
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_user_login_with_invalid_password(self):
        data = {
            "username": "testuser",
            "password": "WrongPassword123"
        }

        response = self.client.post(
            self.login_url,
            data
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # -------------------------------
    # Current User Tests
    # -------------------------------

    def test_get_current_user(self):
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["username"],
            "testuser"
        )

        self.assertEqual(
            response.data["role"],
            "customer"
        )

    def test_current_user_without_token(self):
        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # -------------------------------
    # JWT Refresh Token Test
    # -------------------------------

    def test_refresh_token(self):
        refresh = RefreshToken.for_user(self.user)

        response = self.client.post(
            self.refresh_url,
            {"refresh": str(refresh)}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)

    # -------------------------------
    # Role Permission Tests
    # -------------------------------

    def test_customer_permission(self):
        permission = IsCustomer()

        request = SimpleNamespace(user=self.user)

        self.assertTrue(
            permission.has_permission(request, None)
        )

    def test_seller_permission(self):
        seller = User.objects.create_user(
            username="seller_test",
            password="SellerPassword@123"
        )

        UserProfile.objects.create(
            user=seller,
            role=UserProfile.Role.SELLER
        )

        permission = IsSeller()

        request = SimpleNamespace(user=seller)

        self.assertTrue(
            permission.has_permission(request, None)
        )

    def test_admin_permission(self):
        admin = User.objects.create_user(
            username="admin_test",
            password="AdminPassword@123",
            is_staff=True
        )

        permission = IsAdmin()

        request = SimpleNamespace(user=admin)

        self.assertTrue(
            permission.has_permission(request, None)
        )

class UserProfileAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="profileuser",
            email="profile@example.com",
            password="TestPassword@123"
        )

        self.profile = UserProfile.objects.create(
            user=self.user,
            role=UserProfile.Role.CUSTOMER,
            phone_number="9876543210"
        )

        self.client.force_authenticate(user = self.user)

        self.profile_url = "/api/accounts/profile/"
        self.change_password_url = "/api/accounts/change-password/"

        # Profile retrieval

    def test_get_user_profile(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "profileuser")
        self.assertEqual(response.data["email"], "profile@example.com")
        self.assertEqual(response.data["phone_number"], "9876543210")

    # Profile update

    def test_update_profile_using_patch(self):
        data = {
            "first_name": "Aryan",
            "phone_number": "9999999999"
        }

        response = self.client.patch(self.profile_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.profile.refresh_from_db()

        self.assertEqual(self.user.first_name, "Aryan")
        self.assertEqual(self.profile.phone_number, "9999999999")

    def test_update_profile_using_put(self):
        data = {
            "first_name": "Aryan",
            "last_name": "Dewangan",
            "email": "aryan@example.com",
            "phone_number": "9999999999"
        }

        response = self.client.put(self.profile_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.profile.refresh_from_db()

        self.assertEqual(self.user.first_name, "Aryan")
        self.assertEqual(self.user.last_name, "Dewangan")
        self.assertEqual(self.user.email, "aryan@example.com")
        self.assertEqual(self.profile.phone_number, "9999999999")

    def test_user_cannot_change_own_role(self):
        response = self.client.patch(
            self.profile_url,
            {"role": "seller"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.role,
            UserProfile.Role.CUSTOMER
        )

    def test_profile_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.profile_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # Password change

    def test_change_password_successfully(self):
        data = {
            "current_password": "TestPassword@123",
            "new_password": "NewSecurePassword@456",
            "confirm_password": "NewSecurePassword@456"
        }

        response = self.client.post(
            self.change_password_url,
            data
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password("NewSecurePassword@456")
        )

    def test_change_password_with_incorrect_current_password(self):
        data = {
            "current_password": "WrongPassword@123",
            "new_password": "NewSecurePassword@456",
            "confirm_password": "NewSecurePassword@456"
        }

        response = self.client.post(self.change_password_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_change_password_with_mismatched_passwords(self):
        data = {
            "current_password": "TestPassword@123",
            "new_password": "NewSecurePassword@456",
            "confirm_password": "DifferentPassword@456"
        }

        response = self.client.post(self.change_password_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_old_password_does_not_work_after_change(self):
        self.user.set_password("NewSecurePassword@456")
        self.user.save()

        self.user.refresh_from_db()

        self.assertFalse(
            self.user.check_password("TestPassword@123")
        )

        self.assertTrue(
            self.user.check_password("NewSecurePassword@456")
        )