
import uuid

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import Order
from .permissions import IsCustomerOrAdmin
from .serializers import (
    CheckoutSerializer,
    OrderSerializer,
)
from .services import create_order


class OrderViewSet(viewsets.ModelViewSet):

    serializer_class = OrderSerializer

    def get_permissions(self):

        if self.action == "update_status":
            return [IsAdminUser()]

        return [IsCustomerOrAdmin()]

    def get_queryset(self):

        user = self.request.user

        queryset = Order.objects.prefetch_related(
            "items",
            "items__product"
        )

        if user.is_staff:
            return queryset

        return queryset.filter(customer=user)

    def create(self, request, *args, **kwargs):

        raise ValidationError(
            "Use the checkout endpoint to create an order."
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="checkout"
    )
    def checkout(self, request):

        serializer = CheckoutSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        key_value = request.headers.get("Idempotency-Key")

        try:
            checkout_key = uuid.UUID(key_value)
        except (ValueError, TypeError, AttributeError):
            raise ValidationError({
                "Idempotency-Key": (
                    "A valid UUID idempotency key is required."
                )
            })

        order, created = create_order(
            customer=request.user,
            checkout_key=checkout_key,
            shipping_address=serializer.validated_data[
                "shipping_address"
            ],
            phone=serializer.validated_data["phone"],
        )

        response_serializer = self.get_serializer(order)

        return Response(
            response_serializer.data,
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            )
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminUser],
        url_path="status"
    )
    def update_status(self, request, pk=None):

        allowed_transitions = {
            Order.Status.PENDING: [
                Order.Status.CONFIRMED,
                Order.Status.CANCELLED,
            ],
            Order.Status.CONFIRMED: [
                Order.Status.PROCESSING,
                Order.Status.CANCELLED,
            ],
            Order.Status.PROCESSING: [
                Order.Status.SHIPPED,
                Order.Status.CANCELLED,
            ],
            Order.Status.SHIPPED: [
                Order.Status.DELIVERED,
            ],
            Order.Status.DELIVERED: [],
            Order.Status.CANCELLED: [],
        }

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk
            )

            new_status = request.data.get("status")

            if new_status not in Order.Status.values:
                raise ValidationError({
                    "status": "Invalid order status."
                })

            if new_status not in allowed_transitions[order.status]:
                raise ValidationError({
                    "status": (
                        f"Cannot change {order.status} "
                        f"to {new_status}."
                    )
                })

            order.status = new_status
            order.save(update_fields=["status", "updated_at"])

        return Response(self.get_serializer(order).data)