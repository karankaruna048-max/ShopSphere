
from rest_framework import serializers


class CouponApplySerializer(serializers.Serializer):
    coupon_code = serializers.CharField(max_length=50)
    order_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )
