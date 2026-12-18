
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError

from cart.models import Cart, CartItem
from products.models import Product

from .models import Order, OrderItem


@transaction.atomic

@transaction.atomic
def create_order(
    *,
    customer,
    checkout_key,
    shipping_address,
    phone
):
    # Locking read: check duplicate checkout first.
    existing_order = Order.objects.select_for_update().filter(
        customer=customer,
        checkout_key=checkout_key
    ).first()

    if existing_order:
        return existing_order, False

    try:
        cart = Cart.objects.select_for_update().get(
            user=customer
        )
    except Cart.DoesNotExist:
        raise ValidationError({"cart": "Cart does not exist."})

    cart_items = list(
        CartItem.objects.select_for_update()
        .filter(cart=cart)
        .order_by("product_id")
    )

    if not cart_items:
        raise ValidationError({"cart": "Your cart is empty."})

    product_ids = [item.product_id for item in cart_items]

    products = {
        product.id: product
        for product in Product.objects.select_for_update()
        .filter(id__in=product_ids)
        .order_by("id")
    }

    order_lines = []
    subtotal = Decimal("0.00")

    for item in cart_items:
        product = products.get(item.product_id)

        if product is None or not product.is_active:
            raise ValidationError({
                "product": "A product is unavailable."
            })

        if item.quantity <= 0 or product.stock < item.quantity:
            raise ValidationError({
                "stock": f"Insufficient stock for {product.name}."
            })

        unit_price = product.price
        line_total = unit_price * item.quantity
        subtotal += line_total

        order_lines.append({
            "product": product,
            "product_name": product.name,
            "unit_price": unit_price,
            "quantity": item.quantity,
            "line_total": line_total,
        })

    try:
        # Nested atomic creates a savepoint.
        with transaction.atomic():
            order = Order.objects.create(
                customer=customer,
                checkout_key=checkout_key,
                subtotal=subtotal,
                shipping_address=shipping_address,
                phone=phone,
                status=Order.Status.PENDING,
            )

    except IntegrityError:
        # The failed savepoint has been rolled back.
        existing_order = Order.objects.filter(
            customer=customer,
            checkout_key=checkout_key
        ).first()

        if existing_order:
            return existing_order, False

        raise

    for line in order_lines:
        OrderItem.objects.create(
            order=order,
            product=line["product"],
            product_name=line["product_name"],
            unit_price=line["unit_price"],
            quantity=line["quantity"],
            line_total=line["line_total"],
        )

        Product.objects.filter(
            id=line["product"].id
        ).update(
            stock=F("stock") - line["quantity"]
        )

    CartItem.objects.filter(cart=cart).delete()

    return order, True

