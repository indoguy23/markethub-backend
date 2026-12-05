
from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import UserProfile

from orders.models import Order, OrderItem

from django.utils import timezone

from decimal import Decimal

from categories.models import Category
from products.models import Product 
from payments.models import Payment

class AdminDashboardOverviewTests(APITestCase):

    def setUp(self):
        self.dashboard_url = "/api/admin/dashboard/overview/"

        # Create admin user
        self.admin = User.objects.create_user(
            username="admin_test",
            email="admin@example.com",
            password="AdminPassword@123",
            is_staff=True
        )

        # Create customer user
        self.customer = User.objects.create_user(
            username="customer_test",
            email="customer@example.com",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

    def test_admin_can_access_dashboard(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_customer_cannot_access_dashboard(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_dashboard(self):
        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_dashboard_response_contains_all_sections(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("users", response.data)
        self.assertIn("products", response.data)
        self.assertIn("categories", response.data)
        self.assertIn("orders", response.data)
        self.assertIn("revenue", response.data)

    def test_dashboard_user_statistics(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.data["users"]["total"], 1)
        self.assertEqual(response.data["users"]["customers"], 1)
        self.assertEqual(response.data["users"]["sellers"], 0)

class RecentOrdersAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/recent-orders/"

        self.admin = User.objects.create_user(
            username="recent_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="recent_customer",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

    def create_order(self, user):
        return Order.objects.create(
            user=user,
            total_amount="1500.00",
            shipping_address="123 Test Street",
            shipping_city="Bangalore",
            shipping_state="Karnataka",
            shipping_postal_code="560001",
            shipping_phone="9876543210"
        )

    def test_admin_can_access_recent_orders(self):
        self.client.force_authenticate(user=self.admin)

        self.create_order(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_recent_orders_returns_latest_ten(self):
        self.client.force_authenticate(user=self.admin)

        for _ in range(12):
            self.create_order(self.customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 10)
        self.assertEqual(len(response.data["results"]), 10)

    def test_customer_cannot_access_recent_orders(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_recent_orders(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class UserAnalyticsAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/user-analytics/"

        self.admin = User.objects.create_user(
            username="analytics_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="analytics_customer",
            email="customer@example.com",
            password="CustomerPassword@123"
        )

        self.customer_profile = UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        self.seller = User.objects.create_user(
            username="analytics_seller",
            email="seller@example.com",
            password="SellerPassword@123"
        )

        UserProfile.objects.create(
            user=self.seller,
            role=UserProfile.Role.SELLER
        )

        self.client.force_authenticate(user=self.admin)

    def test_admin_can_access_user_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_analytics_returns_correct_role_counts(self):
        response = self.client.get(self.url)

        summary = response.data["summary"]

        self.assertEqual(summary["total_users"], 2)
        self.assertEqual(summary["customers"], 1)
        self.assertEqual(summary["sellers"], 1)
        self.assertEqual(summary["admins"], 1)

    def test_user_analytics_contains_registration_statistics(self):
        response = self.client.get(self.url)

        summary = response.data["summary"]

        self.assertIn("new_users_today", summary)
        self.assertIn("new_users_this_month", summary)

    def test_user_analytics_returns_recent_users(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["recent_users"]), 2)

    def test_customer_cannot_access_user_analytics(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_user_analytics(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class ProductAnalyticsAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/product-analytics/"

        self.admin = User.objects.create_user(
            username="product_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="product_customer",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        self.client.force_authenticate(user=self.admin)

        self.category = Category.objects.create(
            name="Analytics Electronics"
        )

        self.product1 = Product.objects.create(
            category=self.category,
            name="Laptop",
            price=Decimal("50000.00"),
            stock=0,
            is_active=True
        )

        self.product2 = Product.objects.create(
            category=self.category,
            name="Mobile",
            price=Decimal("20000.00"),
            stock=3,
            is_active=True
        )

        self.product3 = Product.objects.create(
            category=self.category,
            name="Headphones",
            price=Decimal("2000.00"),
            stock=20,
            is_active=False
        )

    def test_admin_can_access_product_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_product_stock_statistics(self):
        response = self.client.get(self.url)

        summary = response.data["summary"]

        self.assertEqual(summary["total_products"], 3)
        self.assertEqual(summary["active_products"], 2)
        self.assertEqual(summary["inactive_products"], 1)
        self.assertEqual(summary["out_of_stock_products"], 1)
        self.assertEqual(summary["low_stock_products"], 1)

    def test_top_selling_products(self):
        order = Order.objects.create(
            user=self.customer,
            total_amount=Decimal("100000.00"),
            status=Order.Status.DELIVERED,
            shipping_address="123 Test Street",
            shipping_city="Bangalore",
            shipping_state="Karnataka",
            shipping_postal_code="560001",
            shipping_phone="9876543210"
        )

        OrderItem.objects.create(
            order=order,
            product=self.product1,
            product_name="Laptop",
            price=Decimal("50000.00"),
            quantity=2
        )

        response = self.client.get(self.url)

        top_products = response.data["top_selling_products"]

        self.assertEqual(len(top_products), 1)
        self.assertEqual(top_products[0]["product_name"], "Laptop")
        self.assertEqual(top_products[0]["units_sold"], 2)

    def test_customer_cannot_access_product_analytics(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_product_analytics(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class OrderAnalyticsAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/order-analytics/"

        self.admin = User.objects.create_user(
            username="order_analytics_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="order_analytics_customer",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        self.client.force_authenticate(user=self.admin)

    def create_order(self, status_value):
        return Order.objects.create(
            user=self.customer,
            total_amount="1500.00",
            status=status_value,
            shipping_address="123 Test Street",
            shipping_city="Bangalore",
            shipping_state="Karnataka",
            shipping_postal_code="560001",
            shipping_phone="9876543210"
        )

    def test_admin_can_access_order_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_order_status_breakdown(self):
        self.create_order(Order.Status.PENDING)
        self.create_order(Order.Status.PENDING)
        self.create_order(Order.Status.CONFIRMED)
        self.create_order(Order.Status.DELIVERED)
        self.create_order(Order.Status.CANCELLED)

        response = self.client.get(self.url)

        summary = response.data["summary"]

        self.assertEqual(summary["total_orders"], 5)
        self.assertEqual(summary["pending_orders"], 2)
        self.assertEqual(summary["confirmed_orders"], 1)
        self.assertEqual(summary["delivered_orders"], 1)
        self.assertEqual(summary["cancelled_orders"], 1)

    def test_orders_last_30_days(self):
        self.create_order(Order.Status.PENDING)
        self.create_order(Order.Status.DELIVERED)

        response = self.client.get(self.url)

        self.assertEqual(
            response.data["summary"]["orders_last_30_days"],
            2
        )

    def test_daily_order_trends(self):
        self.create_order(Order.Status.PENDING)
        self.create_order(Order.Status.CONFIRMED)

        response = self.client.get(self.url)

        daily_trends = response.data["daily_trends"]

        self.assertEqual(len(daily_trends), 1)
        self.assertEqual(daily_trends[0]["total_orders"], 2)

    def test_customer_cannot_access_order_analytics(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_order_analytics(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class RevenueAnalyticsAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/revenue-analytics/"

        self.admin = User.objects.create_user(
            username="revenue_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="revenue_customer",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        self.client.force_authenticate(user=self.admin)

        self.order = Order.objects.create(
            user=self.customer,
            total_amount=Decimal("3000.00"),
            shipping_address="123 Test Street",
            shipping_city="Bangalore",
            shipping_state="Karnataka",
            shipping_postal_code="560001",
            shipping_phone="9876543210"
        )

    def create_payment(self, amount, payment_status):
        return Payment.objects.create(
            order=self.order,
            payment_method=Payment.PaymentMethod.MOCK,
            amount=Decimal(amount),
            currency="INR",
            status=payment_status
        )

    def test_admin_can_access_revenue_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_total_revenue_includes_only_successful_payments(self):
        self.create_payment(
            "1000.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            "500.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            "2000.00",
            Payment.PaymentStatus.FAILED
        )

        response = self.client.get(self.url)

        summary = response.data["summary"]

        self.assertEqual(
            Decimal(str(summary["total_revenue"])),
            Decimal("1500.00")
        )

        self.assertEqual(summary["total_transactions"], 2)

    def test_payment_statistics(self):
        self.create_payment(
            "1000.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            "500.00",
            Payment.PaymentStatus.FAILED
        )

        self.create_payment(
            "300.00",
            Payment.PaymentStatus.PENDING
        )

        response = self.client.get(self.url)

        statistics = response.data["payment_statistics"]

        self.assertEqual(statistics["failed_payments"], 1)
        self.assertEqual(statistics["pending_payments"], 1)

    def test_daily_revenue_contains_successful_payments(self):
        self.create_payment(
            "1000.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            "500.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        response = self.client.get(self.url)

        daily_revenue = response.data["daily_revenue"]

        self.assertEqual(len(daily_revenue), 1)
        self.assertEqual(
            Decimal(str(daily_revenue[0]["revenue"])),
            Decimal("1500.00")
        )
        self.assertEqual(daily_revenue[0]["transactions"], 2)

    def test_customer_cannot_access_revenue_analytics(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_revenue_analytics(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


class SalesAnalyticsAPITests(APITestCase):

    def setUp(self):
        self.url = "/api/admin/dashboard/sales-analytics/"

        self.admin = User.objects.create_user(
            username="sales_admin",
            password="AdminPassword@123",
            is_staff=True
        )

        self.customer = User.objects.create_user(
            username="sales_customer",
            password="CustomerPassword@123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        self.client.force_authenticate(user=self.admin)

        self.today = timezone.localdate()

    def create_order(self):
        return Order.objects.create(
            user=self.customer,
            total_amount=Decimal("3000.00"),
            shipping_address="123 Test Street",
            shipping_city="Bangalore",
            shipping_state="Karnataka",
            shipping_postal_code="560001",
            shipping_phone="9876543210"
        )

    def create_payment(self, order, amount, payment_status):
        return Payment.objects.create(
            order=order,
            payment_method=Payment.PaymentMethod.MOCK,
            amount=Decimal(amount),
            currency="INR",
            status=payment_status
        )

    def test_admin_can_access_sales_analytics(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_sales_summary_calculates_successful_payments(self):
        order = self.create_order()

        self.create_payment(
            order,
            "1000.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            order,
            "500.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        self.create_payment(
            order,
            "2000.00",
            Payment.PaymentStatus.FAILED
        )

        response = self.client.get(
            self.url,
            {
                "start_date": self.today.isoformat(),
                "end_date": self.today.isoformat()
            }
        )

        summary = response.data["summary"]

        self.assertEqual(
            Decimal(str(summary["total_sales"])),
            Decimal("1500.00")
        )

        self.assertEqual(summary["total_transactions"], 2)
        self.assertEqual(summary["total_orders"], 1)

    def test_sales_date_filters(self):
        order = self.create_order()

        self.create_payment(
            order,
            "1000.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        response = self.client.get(
            self.url,
            {
                "start_date": self.today.isoformat(),
                "end_date": self.today.isoformat()
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["filters"]["start_date"],
            self.today
        )

    def test_daily_and_monthly_sales_are_returned(self):
        order = self.create_order()

        self.create_payment(
            order,
            "1500.00",
            Payment.PaymentStatus.SUCCESSFUL
        )

        response = self.client.get(
            self.url,
            {
                "start_date": self.today.isoformat(),
                "end_date": self.today.isoformat()
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(len(response.data["daily_sales"]), 1)
        self.assertEqual(len(response.data["monthly_sales"]), 1)

    def test_invalid_start_date_is_rejected(self):
        response = self.client.get(
            self.url,
            {
                "start_date": "invalid-date"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_start_date_cannot_be_after_end_date(self):
        response = self.client.get(
            self.url,
            {
                "start_date": "2026-12-10",
                "end_date": "2026-12-01"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_customer_cannot_access_sales_analytics(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_unauthenticated_user_cannot_access_sales_analytics(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
