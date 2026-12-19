
from rest_framework import serializers
from orders.models import Order
from .models import Payment


class PaymentCreateSerializer(serializers.Serializer):

    order = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all()
    )

    def validate_order(self, order):

        user = self.context["request"].user

        if order.customer_id != user.id:
            raise serializers.ValidationError(
                "You cannot pay for another customer's order."
            )

        if order.status != "PENDING":
            raise serializers.ValidationError(
                "This order is not awaiting payment."
            )

        if order.subtotal <= 0:
            raise serializers.ValidationError(
                "Invalid order amount."
            )

        return order


class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = [
            "id",
            "order",
            "gateway_order_id",
            "gateway_payment_id",
            "amount",
            "currency",
            "status",
            "created_at",
        ]

        read_only_fields = fields
