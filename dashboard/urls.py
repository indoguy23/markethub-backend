
from django.urls import path

from .views import (
    AdminDashboardOverviewView,
    RecentOrdersView,
    UserAnalyticsView,
    ProductAnalyticsView,
    OrderAnalyticsView,
    RevenueAnalyticsView,
    SalesAnalyticsView,
)

urlpatterns = [
    path(
        "overview/",
        AdminDashboardOverviewView.as_view(),
        name="admin-dashboard-overview"
    ),
    path(
        "recent-orders/",
        RecentOrdersView.as_view(),
        name="admin-dashboard-recent-orders"
    ),

    path(
        "user-analytics/",
        UserAnalyticsView.as_view(),
        name="admin-dashboard-user-analytics"
    ),
    
    path(
        "product-analytics/",
        ProductAnalyticsView.as_view(),
        name="admin-dashboard-product-analytics"
    ),

    path(
        "order-analytics/",
        OrderAnalyticsView.as_view(),
        name="admin-dashboard-order-analytics"
    ),

    path(
        "revenue-analytics/",
        RevenueAnalyticsView.as_view(),
        name="admin-dashboard-revenue-analytics"
    ),
    path(
        "sales-analytics/",
        SalesAnalyticsView.as_view(),
        name="admin-dashboard-sales-analytics"
    ),

]
