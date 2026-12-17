
from django.db.models import Prefetch
from rest_framework.response import Response

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from .models import Cart, CartItem, WishlistItem
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    WishlistSerializer
)
from .permissions import IsCartOwner, IsCustomer


class CartViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = CartSerializer

    permission_classes = [IsAuthenticated,IsCustomer]

    def get_queryset(self):

        return Cart.objects.filter(
            user=self.request.user
        ).prefetch_related(
            Prefetch(
                "items",
                queryset=CartItem.objects.select_related(
                    "product",
                    "product__category"
                )
            )
        )

    def list(self, request, *args, **kwargs):

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = self.get_serializer(cart)

        return Response(serializer.data)


class CartItemViewSet(viewsets.ModelViewSet):

    serializer_class = CartItemSerializer

    permission_classes = [
        IsAuthenticated,
        IsCartOwner,
        IsCustomer
    ]

    http_method_names = [
        "get", "post", "patch", "delete", "head", "options"
    ]

    def get_queryset(self):

        return CartItem.objects.filter(
            cart__user=self.request.user
        ).select_related(
            "product",
            "product__category"
        )

    def perform_create(self, serializer):

        cart, created = Cart.objects.get_or_create(
            user=self.request.user
        )

        serializer.save(cart=cart)


class WishlistViewSet(viewsets.ModelViewSet):

    serializer_class = WishlistSerializer

    permission_classes = [
        IsAuthenticated,
        IsCartOwner,
        IsCustomer
    ]

    http_method_names = [
        "get", "post", "delete", "head", "options"
    ]

    def get_queryset(self):

        return WishlistItem.objects.filter(
            user=self.request.user
        ).select_related(
            "product",
            "product__category"
        )

    def perform_create(self, serializer):

        product = serializer.validated_data["product"]

        wishlist_item, created = WishlistItem.objects.get_or_create(
            user=self.request.user,
            product=product
        )

        if not created:
            raise ValidationError(
                {"product_id": "Product already exists in wishlist."}
            )

        serializer.instance = wishlist_item
