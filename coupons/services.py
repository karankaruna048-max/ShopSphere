
from decimal import Decimal

from django.utils import timezone

from .models import Coupon, CouponUsage


def calculate_coupon_discount(*, coupon_code, user, order_amount):

    order_amount = Decimal(str(order_amount))

    if order_amount <= 0:
        raise ValueError("Order amount must be greater than zero.")

    # Find active coupon
    try:
        coupon = Coupon.objects.get(
            code__iexact=coupon_code.strip(),
            is_active=True
        )
    except Coupon.DoesNotExist:
        raise ValueError("Invalid coupon code.")

    now = timezone.now()

    # Check validity period
    if now < coupon.valid_from or now > coupon.valid_until:
        raise ValueError("Coupon has expired or is not yet valid.")

    # Check minimum order amount
    if order_amount < coupon.minimum_order_amount:
        raise ValueError(
            f"Minimum order amount is ₹{coupon.minimum_order_amount}."
        )

    # Check total usage limit
    if (
        coupon.usage_limit is not None
        and coupon.used_count >= coupon.usage_limit
    ):
        raise ValueError("Coupon usage limit reached.")

    # Check per-user usage limit
    user_usage_count = CouponUsage.objects.filter(
        coupon=coupon,
        user=user
    ).count()

    if user_usage_count >= coupon.per_user_limit:
        raise ValueError("You have already used this coupon the maximum number of times.")

    # Calculate discount
    if coupon.discount_type == "PERCENTAGE":
        discount = (
            order_amount * coupon.discount_value / Decimal("100")
        )

        # Apply maximum discount cap
        if coupon.maximum_discount is not None:
            discount = min(discount, coupon.maximum_discount)

    else:
        discount = coupon.discount_value

    # Discount cannot exceed order amount
    discount = min(discount, order_amount)

    return {
        "coupon": coupon,
        "discount_amount": discount.quantize(Decimal("0.01")),
        "final_amount": (order_amount - discount).quantize(Decimal("0.01")),
    }
