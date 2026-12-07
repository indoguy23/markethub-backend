from django.contrib.auth.models import User
from django.db.models import Sum, Count, Avg

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from accounts.models import UserProfile
from accounts.permissions import IsAdmin
from categories.models import Category
from products.models import Product
from orders.models import Order, OrderItem
from payments.models import Payment

from orders.serializers import OrderSerializer

from drf_spectacular.utils import extend_schema

from .serializers import (
    AdminDashboardOverviewSerializer,
    RecentOrdersResponseSerializer,
    UserAnalyticsResponseSerializer,
    ProductAnalyticsResponseSerializer,
    OrderAnalyticsResponseSerializer,
    RevenueAnalyticsResponseSerializer,
    SalesAnalyticsResponseSerializer,
    DashboardErrorSerializer,
)

from django.utils import timezone
from datetime import timedelta

from datetime import timedelta
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncDate, TruncMonth
from django.utils.dateparse import parse_date


class AdminDashboardOverviewView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        tags=["Dashboard"],
        summary="Get admin dashboard overview",
        responses={200: AdminDashboardOverviewSerializer}
    )

    def get(self, request):
        # User statistics
        total_users = UserProfile.objects.count()

        total_customers = UserProfile.objects.filter(
            role=UserProfile.Role.CUSTOMER
        ).count()

        total_sellers = UserProfile.objects.filter(
            role=UserProfile.Role.SELLER
        ).count()

        # Product statistics
        total_products = Product.objects.count()

        active_products = Product.objects.filter(
            is_active=True
        ).count()

        inactive_products = Product.objects.filter(
            is_active=False
        ).count()

        # Category statistics
        total_categories = Category.objects.count()

        # Order statistics
        total_orders = Order.objects.count()

        pending_orders = Order.objects.filter(
            status=Order.Status.PENDING
        ).count()

        delivered_orders = Order.objects.filter(
            status=Order.Status.DELIVERED
        ).count()

        cancelled_orders = Order.objects.filter(
            status=Order.Status.CANCELLED
        ).count()

        # Revenue statistics
        successful_payments = Payment.objects.filter(
            status=Payment.PaymentStatus.SUCCESSFUL
        )

        total_revenue = successful_payments.aggregate(
            total=Sum("amount")
        )["total"] or 0

        return Response(
            {
                "users": {
                    "total": total_users,
                    "customers": total_customers,
                    "sellers": total_sellers,
                },
                "products": {
                    "total": total_products,
                    "active": active_products,
                    "inactive": inactive_products,
                },
                "categories": {
                    "total": total_categories,
                },
                "orders": {
                    "total": total_orders,
                    "pending": pending_orders,
                    "delivered": delivered_orders,
                    "cancelled": cancelled_orders,
                },
                "revenue": {
                    "total": total_revenue,
                    "currency": "INR",
                },
            },
            status=status.HTTP_200_OK
        )


class RecentOrdersView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get recent orders", responses={200: RecentOrdersResponseSerializer})

    def get(self, request):
        recent_orders = (
            Order.objects
            .select_related("user")
            .prefetch_related("items")
            .order_by("-created_at")[:10]
        )

        serializer = OrderSerializer(
            recent_orders,
            many=True
        )

        return Response(
            {
                "count": len(serializer.data),
                "results": serializer.data,
            },
            status=status.HTTP_200_OK
        )


class UserAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get user analytics", responses={200: UserAnalyticsResponseSerializer})

    def get(self, request):
        today = timezone.localdate()

        month_start = today.replace(day=1)

        profiles = UserProfile.objects.select_related("user")

        total_users = profiles.count()

        total_customers = profiles.filter(
            role=UserProfile.Role.CUSTOMER
        ).count()

        total_sellers = profiles.filter(
            role=UserProfile.Role.SELLER
        ).count()

        total_admins = User.objects.filter(
            is_staff=True
        ).count()

        new_users_today = profiles.filter(
            created_at__date=today
        ).count()

        new_users_this_month = profiles.filter(
            created_at__date__gte=month_start,
            created_at__date__lte=today
        ).count()

        recent_users = profiles.order_by("-created_at")[:10]

        recent_users_data = [
            {
                "id": profile.user.id,
                "username": profile.user.username,
                "email": profile.user.email,
                "role": profile.role,
                "created_at": profile.created_at,
            }
            for profile in recent_users
        ]

        return Response(
            {
                "summary": {
                    "total_users": total_users,
                    "customers": total_customers,
                    "sellers": total_sellers,
                    "admins": total_admins,
                    "new_users_today": new_users_today,
                    "new_users_this_month": new_users_this_month,
                },
                "recent_users": recent_users_data,
            },
            status=status.HTTP_200_OK
        )


class ProductAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get product analytics", responses={200: ProductAnalyticsResponseSerializer})

    def get(self, request):
        # Product statistics
        total_products = Product.objects.count()

        active_products = Product.objects.filter(
            is_active=True
        ).count()

        inactive_products = Product.objects.filter(
            is_active=False
        ).count()

        out_of_stock_products = Product.objects.filter(
            stock=0
        ).count()

        low_stock_products = Product.objects.filter(
            stock__gt=0,
            stock__lte=5
        ).count()

        # Top-selling products
        completed_sales_statuses = [
            Order.Status.CONFIRMED,
            Order.Status.PROCESSING,
            Order.Status.SHIPPED,
            Order.Status.DELIVERED,
        ]

        top_selling_products = (
            OrderItem.objects
            .filter(order__status__in=completed_sales_statuses)
            .values("product_id", "product_name")
            .annotate(units_sold=Sum("quantity"))
            .order_by("-units_sold")[:5]
        )

        return Response(
            {
                "summary": {
                    "total_products": total_products,
                    "active_products": active_products,
                    "inactive_products": inactive_products,
                    "out_of_stock_products": out_of_stock_products,
                    "low_stock_products": low_stock_products,
                },
                "top_selling_products": list(top_selling_products),
            },
            status=status.HTTP_200_OK
        )



class OrderAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get order analytics", responses={200: OrderAnalyticsResponseSerializer})

    def get(self, request):
        # Total orders
        total_orders = Order.objects.count()

        # Order status breakdown
        status_breakdown = {
            status_value: 0
            for status_value, _ in Order.Status.choices
        }

        status_counts = (
            Order.objects
            .values("status")
            .annotate(count=Count("id"))
        )

        for item in status_counts:
            status_breakdown[item["status"]] = item["count"]

        # Orders created in the last 30 days
        today = timezone.localdate()
        start_date = today - timedelta(days=29)

        recent_orders = Order.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=today
        )

        orders_last_30_days = recent_orders.count()

        # Daily order trends
        daily_trends = (
            recent_orders
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(total_orders=Count("id"))
            .order_by("date")
        )

        return Response(
            {
                "summary": {
                    "total_orders": total_orders,
                    "pending_orders": status_breakdown["pending"],
                    "confirmed_orders": status_breakdown["confirmed"],
                    "processing_orders": status_breakdown["processing"],
                    "shipped_orders": status_breakdown["shipped"],
                    "delivered_orders": status_breakdown["delivered"],
                    "cancelled_orders": status_breakdown["cancelled"],
                    "orders_last_30_days": orders_last_30_days,
                },
                "status_breakdown": status_breakdown,
                "daily_trends": list(daily_trends),
            },
            status=status.HTTP_200_OK
        )


class RevenueAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get revenue analytics", responses={200: RevenueAnalyticsResponseSerializer})

    def get(self, request):
        today = timezone.localdate()
        start_date = today - timedelta(days=29)

        # Successful payments
        successful_payments = Payment.objects.filter(
            status=Payment.PaymentStatus.SUCCESSFUL
        )

        # Overall revenue statistics
        revenue_summary = successful_payments.aggregate(
            total_revenue=Sum("amount"),
            total_transactions=Count("id"),
            average_transaction=Avg("amount"),
        )

        total_revenue = revenue_summary["total_revenue"] or 0
        total_transactions = revenue_summary["total_transactions"]
        average_transaction = revenue_summary["average_transaction"] or 0

        # Revenue generated in the last 30 days
        recent_successful_payments = successful_payments.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=today
        )

        revenue_last_30_days = (
            recent_successful_payments.aggregate(
                total=Sum("amount")
            )["total"] or 0
        )

        # Daily revenue trends
        daily_revenue = (
            recent_successful_payments
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(
                revenue=Sum("amount"),
                transactions=Count("id")
            )
            .order_by("date")
        )

        # Payment status statistics
        failed_payments = Payment.objects.filter(
            status=Payment.PaymentStatus.FAILED
        ).count()

        pending_payments = Payment.objects.filter(
            status=Payment.PaymentStatus.PENDING
        ).count()

        return Response(
            {
                "summary": {
                    "total_revenue": total_revenue,
                    "total_transactions": total_transactions,
                    "average_transaction": average_transaction,
                    "revenue_last_30_days": revenue_last_30_days,
                    "currency": "INR",
                },
                "payment_statistics": {
                    "failed_payments": failed_payments,
                    "pending_payments": pending_payments,
                },
                "daily_revenue": list(daily_revenue),
            },
            status=status.HTTP_200_OK
        )


class SalesAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(summary="Get sales analytics", responses={200: SalesAnalyticsResponseSerializer, 400: DashboardErrorSerializer})

    def get(self, request):
        today = timezone.localdate()

        start_date = parse_date(
            request.query_params.get("start_date", "")
        )
        end_date = parse_date(
            request.query_params.get("end_date", "")
        )

        if request.query_params.get("start_date") and not start_date:
            return Response(
                {"message": "Invalid start_date. Use YYYY-MM-DD format."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if request.query_params.get("end_date") and not end_date:
            return Response(
                {"message": "Invalid end_date. Use YYYY-MM-DD format."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not start_date and not end_date:
            end_date = today
            start_date = today - timedelta(days=29)
        elif not start_date:
            start_date = end_date - timedelta(days=29)
        elif not end_date:
            end_date = today

        if start_date > end_date:
            return Response(
                {"message": "start_date cannot be later than end_date."},
                status=status.HTTP_400_BAD_REQUEST
            )

        successful_payments = Payment.objects.filter(
            status=Payment.PaymentStatus.SUCCESSFUL,
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        )

        sales_summary = successful_payments.aggregate(
            total_sales=Sum("amount"),
            total_transactions=Count("id"),
            average_order_value=Avg("amount"),
        )

        total_sales = sales_summary["total_sales"] or 0

        total_orders = Order.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lte=end_date
        ).count()

        daily_sales = (
            successful_payments
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(
                revenue=Sum("amount"),
                transactions=Count("id")
            )
            .order_by("date")
        )

        monthly_sales = (
            successful_payments
            .annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(
                revenue=Sum("amount"),
                transactions=Count("id")
            )
            .order_by("month")
        )

        return Response(
            {
                "filters": {
                    "start_date": start_date,
                    "end_date": end_date,
                },
                "summary": {
                    "total_sales": total_sales,
                    "total_transactions": sales_summary["total_transactions"],
                    "average_order_value": (
                        sales_summary["average_order_value"] or 0
                    ),
                    "total_orders": total_orders,
                    "currency": "INR",
                },
                "daily_sales": list(daily_sales),
                "monthly_sales": list(monthly_sales),
            },
            status=status.HTTP_200_OK
        )
