
from rest_framework import serializers

from .models import Cart, CartItem, WishlistItem
from products.models import Product
from products.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):

    product = ProductSerializer(read_only=True)

    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        source="product",
        write_only=True,
        required=True
    )

    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem

        fields = [
            "id",
            "product",
            "product_id",
            "quantity",
            "subtotal",
            "created_at",
            "updated_at"
        ]

        read_only_fields = [
            "id",
            "subtotal",
            "created_at",
            "updated_at"
        ]

    def validate(self, attrs):

        product = attrs.get(
            "product",
            getattr(self.instance, "product", None)
        )

        quantity = attrs.get(
            "quantity",
            getattr(self.instance, "quantity", 1)
        )

        if product is None:
            raise serializers.ValidationError(
                {"product_id": "Product is required."}
            )

        if not product.is_active:
            raise serializers.ValidationError(
                "This product is unavailable."
            )

        if quantity < 1:
            raise serializers.ValidationError(
                {"quantity": "Quantity must be at least 1."}
            )

        if quantity > product.stock:
            raise serializers.ValidationError(
                {
                    "quantity":
                    f"Only {product.stock} items are available."
                }
            )

        return attrs

    def get_subtotal(self, obj):
        return obj.product.price * obj.quantity

    def create(self, validated_data):

        cart = validated_data.pop("cart")
        product = validated_data["product"]
        quantity = validated_data["quantity"]

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity}
        )

        if not created:

            new_quantity = cart_item.quantity + quantity

            if new_quantity > product.stock:
                raise serializers.ValidationError(
                    {
                        "quantity":
                        f"Only {product.stock} items are available. "
                        f"Already in cart: {cart_item.quantity}."
                    }
                )

            cart_item.quantity = new_quantity
            cart_item.save(update_fields=["quantity", "updated_at"])

        return cart_item


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    total_items = serializers.SerializerMethodField()

    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart

        fields = [
            "id",
            "items",
            "total_items",
            "total_price",
            "created_at",
            "updated_at"
        ]

    def get_total_items(self, obj):
        return sum(item.quantity for item in obj.items.all())

    def get_total_price(self, obj):
        return sum(
            item.product.price * item.quantity
            for item in obj.items.all()
        )


class WishlistSerializer(serializers.ModelSerializer):

    product = ProductSerializer(read_only=True)

    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        source="product",
        write_only=True
    )

    class Meta:
        model = WishlistItem

        fields = [
            "id",
            "product",
            "product_id",
            "created_at"
        ]

        read_only_fields = ["id", "created_at"]
