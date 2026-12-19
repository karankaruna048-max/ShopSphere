
import uuid

from decimal import Decimal

from django.db import transaction

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from orders.models import Order
from .models import Payment
from .serializers import (
    PaymentSerializer,
    PaymentCreateSerializer,
)
from .services import get_razorpay_client , get_razorpay_key_id


class PaymentViewSet(ModelViewSet):

    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):

        return Payment.objects.filter(
            order__customer=self.request.user
        ).select_related("order")

    def create(self, request, *args, **kwargs):

        serializer = PaymentCreateSerializer(
            data=request.data,
            context={"request": request}
        )

        serializer.is_valid(raise_exception=True)

        order = serializer.validated_data["order"]

        # Reuse an existing pending payment attempt.
        existing_payment = Payment.objects.filter(
            order=order,
            status=Payment.Status.CREATED
        ).order_by("-created_at").first()

        if existing_payment:
            payment = existing_payment

        else:
            client = get_razorpay_client()

            # Razorpay expects amount in paise.
            amount_in_paise = int(
                order.subtotal * Decimal("100")
            )

            receipt = (
                f"shop_{order.id}_{uuid.uuid4().hex[:8]}"
            )

            try:
                razorpay_order = client.order.create({
                    "amount": amount_in_paise,
                    "currency": "INR",
                    "receipt": receipt,
                    "payment_capture": 1,
                })

            except Exception:
                return Response(
                    {"detail": "Unable to create gateway order."},
                    status=status.HTTP_502_BAD_GATEWAY
                )

            payment = Payment.objects.create(
                order=order,
                gateway_order_id=razorpay_order["id"],
                amount=order.subtotal,
                currency="INR",
            )

        return Response(
            {
                "payment_id": payment.id,
                "razorpay_order_id": payment.gateway_order_id,
                "amount": int(payment.amount * Decimal("100")),
                "currency": payment.currency,
                "key_id": get_razorpay_key_id(),
            },
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="verify"
    )
    def verify(self, request, pk=None):

        payment = self.get_object()

        if payment.status == Payment.Status.PAID:
            return Response({
                "message": "Payment already verified.",
                "status": payment.status,
            })

        razorpay_order_id = request.data.get(
            "razorpay_order_id"
        )

        razorpay_payment_id = request.data.get(
            "razorpay_payment_id"
        )

        razorpay_signature = request.data.get(
            "razorpay_signature"
        )

        if not all([
            razorpay_order_id,
            razorpay_payment_id,
            razorpay_signature
        ]):
            return Response(
                {"detail": "Payment details are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Never trust the order ID supplied by the frontend.
        if razorpay_order_id != payment.gateway_order_id:
            return Response(
                {"detail": "Invalid payment order."},
                status=status.HTTP_400_BAD_REQUEST
            )

        client = get_razorpay_client()

        # Verify Razorpay signature.
        try:
            client.utility.verify_payment_signature({
                "razorpay_order_id": payment.gateway_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature,
            })

        except Exception:
            return Response(
                {"detail": "Invalid payment signature."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch actual payment details from Razorpay.
        try:
            gateway_payment = client.payment.fetch(
                razorpay_payment_id
            )

        except Exception:
            return Response(
                {"detail": "Unable to verify gateway payment status."},
                status=status.HTTP_502_BAD_GATEWAY
            )

        if gateway_payment.get("order_id") != payment.gateway_order_id:
            return Response(
                {"detail": "Payment does not belong to this order."},
                status=status.HTTP_400_BAD_REQUEST
            )

        expected_amount = int(
            payment.amount * Decimal("100")
        )

        if gateway_payment.get("amount") != expected_amount:
            return Response(
                {"detail": "Payment amount mismatch."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if gateway_payment.get("status") != "captured":
            return Response(
                {"detail": "Payment has not been captured."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update ShopSphere database atomically.
        with transaction.atomic():

            payment = Payment.objects.select_for_update().get(
                pk=payment.pk
            )

            order = Order.objects.select_for_update().get(
                pk=payment.order_id
            )

            if payment.status == Payment.Status.PAID:
                return Response({
                    "message": "Payment already verified.",
                    "status": payment.status,
                })

            if order.status != "PENDING":
                return Response(
                    {"detail": "Order is no longer awaiting payment."},
                    status=status.HTTP_409_CONFLICT
                )

            payment.gateway_payment_id = razorpay_payment_id
            payment.status = Payment.Status.PAID

            payment.save()

            order.status = "CONFIRMED"
            order.save(update_fields=["status", "updated_at"])

        return Response({
            "message": "Payment successful.",
            "payment_id": payment.id,
            "order_id": order.id,
            "payment_status": payment.status,
            "order_status": order.status,
        })
