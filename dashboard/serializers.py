
from rest_framework import serializers
from orders.serializers import OrderSerializer


# Admin Dashboard Overview

class UserStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    customers = serializers.IntegerField()
    sellers = serializers.IntegerField()


class ProductStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    active = serializers.IntegerField()
    inactive = serializers.IntegerField()


class CategoryStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()


class OrderStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    delivered = serializers.IntegerField()
    cancelled = serializers.IntegerField()


class RevenueStatisticsSerializer(serializers.Serializer):
    total = serializers.DecimalField(max_digits=14, decimal_places=2)
    currency = serializers.CharField()


class AdminDashboardOverviewSerializer(serializers.Serializer):
    users = UserStatisticsSerializer()
    products = ProductStatisticsSerializer()
    categories = CategoryStatisticsSerializer()
    orders = OrderStatisticsSerializer()
    revenue = RevenueStatisticsSerializer()


# Recent Orders

class RecentOrdersResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    results = OrderSerializer(many=True)


# User Analytics

class UserAnalyticsSummarySerializer(serializers.Serializer):
    total_users = serializers.IntegerField()
    customers = serializers.IntegerField()
    sellers = serializers.IntegerField()
    admins = serializers.IntegerField()
    new_users_today = serializers.IntegerField()
    new_users_this_month = serializers.IntegerField()


class RecentUserSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField(allow_blank=True)
    role = serializers.CharField()
    created_at = serializers.DateTimeField()


class UserAnalyticsResponseSerializer(serializers.Serializer):
    summary = UserAnalyticsSummarySerializer()
    recent_users = RecentUserSerializer(many=True)


# Product Analytics

class ProductAnalyticsSummarySerializer(serializers.Serializer):
    total_products = serializers.IntegerField()
    active_products = serializers.IntegerField()
    inactive_products = serializers.IntegerField()
    out_of_stock_products = serializers.IntegerField()
    low_stock_products = serializers.IntegerField()


class TopSellingProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    product_name = serializers.CharField()
    units_sold = serializers.IntegerField()


class ProductAnalyticsResponseSerializer(serializers.Serializer):
    summary = ProductAnalyticsSummarySerializer()
    top_selling_products = TopSellingProductSerializer(many=True)


# Order Analytics

class OrderAnalyticsSummarySerializer(serializers.Serializer):
    total_orders = serializers.IntegerField()
    pending_orders = serializers.IntegerField()
    confirmed_orders = serializers.IntegerField()
    processing_orders = serializers.IntegerField()
    shipped_orders = serializers.IntegerField()
    delivered_orders = serializers.IntegerField()
    cancelled_orders = serializers.IntegerField()
    orders_last_30_days = serializers.IntegerField()


class DailyOrderTrendSerializer(serializers.Serializer):
    date = serializers.DateField()
    total_orders = serializers.IntegerField()


class OrderAnalyticsResponseSerializer(serializers.Serializer):
    summary = OrderAnalyticsSummarySerializer()
    status_breakdown = serializers.DictField(
        child=serializers.IntegerField()
    )
    daily_trends = DailyOrderTrendSerializer(many=True)


# Revenue Analytics

class RevenueAnalyticsSummarySerializer(serializers.Serializer):
    total_revenue = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_transactions = serializers.IntegerField()
    average_transaction = serializers.DecimalField(
        max_digits=14, decimal_places=2
    )
    revenue_last_30_days = serializers.DecimalField(
        max_digits=14, decimal_places=2
    )
    currency = serializers.CharField()


class PaymentStatisticsSerializer(serializers.Serializer):
    failed_payments = serializers.IntegerField()
    pending_payments = serializers.IntegerField()


class DailyRevenueSerializer(serializers.Serializer):
    date = serializers.DateField()
    revenue = serializers.DecimalField(max_digits=14, decimal_places=2)
    transactions = serializers.IntegerField()


class RevenueAnalyticsResponseSerializer(serializers.Serializer):
    summary = RevenueAnalyticsSummarySerializer()
    payment_statistics = PaymentStatisticsSerializer()
    daily_revenue = DailyRevenueSerializer(many=True)


# Sales Analytics

class SalesAnalyticsFiltersSerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()


class SalesAnalyticsSummarySerializer(serializers.Serializer):
    total_sales = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_transactions = serializers.IntegerField()
    average_order_value = serializers.DecimalField(
        max_digits=14, decimal_places=2
    )
    total_orders = serializers.IntegerField()
    currency = serializers.CharField()


class DailySalesSerializer(serializers.Serializer):
    date = serializers.DateField()
    revenue = serializers.DecimalField(max_digits=14, decimal_places=2)
    transactions = serializers.IntegerField()


class MonthlySalesSerializer(serializers.Serializer):
    month = serializers.DateTimeField()
    revenue = serializers.DecimalField(max_digits=14, decimal_places=2)
    transactions = serializers.IntegerField()


class SalesAnalyticsResponseSerializer(serializers.Serializer):
    filters = SalesAnalyticsFiltersSerializer()
    summary = SalesAnalyticsSummarySerializer()
    daily_sales = DailySalesSerializer(many=True)
    monthly_sales = MonthlySalesSerializer(many=True)


# Common error response

class DashboardErrorSerializer(serializers.Serializer):
    message = serializers.CharField()
