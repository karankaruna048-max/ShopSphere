
from rest_framework import serializers

from .models import Order, OrderItem


class CheckoutSerializer(serializers.Serializer):

    shipping_address = serializers.CharField(
        max_length=1000
    )

    phone = serializers.CharField(
        max_length=15
    )

    def validate_phone(self, value):
        value = value.strip()

        if not value.isdigit() or not 10 <= len(value) <= 15:
            raise serializers.ValidationError(
                "Enter a valid phone number."
            )

        return value


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_name",
            "unit_price",
            "quantity",
            "line_total",
        ]


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "subtotal",
            "shipping_address",
            "phone",
            "items",
            "created_at",
        ]
