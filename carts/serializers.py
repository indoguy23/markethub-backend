from decimal import Decimal
from rest_framework import serializers

from .models import Cart, CartItem
from products.serializers import ProductSerializer

from drf_spectacular.utils import extend_schema_field

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "quantity",
            "added_at",
            "updated_at",
        ]

        read_only_fields = [
            "added_at",
            "updated_at",
        ]

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "items",
            "item_count",
            "total_price",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "created_at",
            "updated_at",
        ]

    @extend_schema_field(serializers.IntegerField())
    def get_item_count(self, obj):
        return sum(item.quantity for item in obj.items.all())

    @extend_schema_field(
        serializers.DecimalField(max_digits=14, decimal_places=2)
    )
    def get_total_price(self, obj):
        total = sum(
            (
                item.product.price * item.quantity for item in obj.items.select_related("product").all()
            ),
            Decimal("0.00")
        )

        return total


# Swagger Documentation Serializers

class AddCartItemRequestSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(
        required=False,
        default=1,
        min_value=1
    )


class UpdateCartItemRequestSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)


class CartActionResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    cart = CartSerializer()


class CartDeleteResponseSerializer(serializers.Serializer):
    message = serializers.CharField()


class CartErrorResponseSerializer(serializers.Serializer):
    error = serializers.CharField()
    available_stock = serializers.IntegerField(required=False)
