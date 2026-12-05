from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('products.urls')),
    path('api/', include('categories.urls')),
    path('api/accounts/', include('accounts.urls')),
    path('api/carts/', include('carts.urls')),
    path('api/orders/', include('orders.urls')),
    path("api/payments/", include("payments.urls")),
    path("api/admin/dashboard/", include("dashboard.urls")),
]
