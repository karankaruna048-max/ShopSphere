
from rest_framework import serializers

from .models import (
    Category,
    Product,
    ProductImage
)


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category

        fields = [
            'id',
            'name',
            'slug',
            'description',
            'is_active',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

    # Field-level validation
    def validate_name(self, value):

        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "Category name must contain at least 2 characters."
            )

        queryset = Category.objects.filter(
            name__iexact=value
        )

        if self.instance:
            queryset = queryset.exclude(
                pk=self.instance.pk
            )

        if queryset.exists():
            raise serializers.ValidationError(
                "A category with this name already exists."
            )

        return value

    # Object-level validation
    def validate(self, attrs):

        name = attrs.get(
            'name',
            self.instance.name if self.instance else None
        )

        slug = attrs.get(
            'slug',
            self.instance.slug if self.instance else None
        )

        if name and slug:
            from django.utils.text import slugify

            if slugify(name) != slug:
                raise serializers.ValidationError({
                    'slug': 'Slug must match the category name.'
                })

        return attrs


class ProductImageSerializer(serializers.ModelSerializer):

    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source='product',
        write_only=True
    )

    class Meta:
        model = ProductImage

        fields = [
            'id',
            'product_id',
            'image',
            'alt_text',
            'is_primary',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]

    def validate_image(self, value):

        max_size = 5 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "Image size cannot exceed 5 MB."
            )

        return value

    def validate(self, attrs):

        product = attrs.get(
            'product',
            self.instance.product if self.instance else None
        )

        is_primary = attrs.get(
            'is_primary',
            self.instance.is_primary if self.instance else False
        )

        if product and is_primary:

            queryset = ProductImage.objects.filter(
                product=product,
                is_primary=True
            )

            if self.instance:
                queryset = queryset.exclude(
                    pk=self.instance.pk
                )

            if queryset.exists():
                raise serializers.ValidationError({
                    'is_primary':
                    'This product already has a primary image.'
                })

        return attrs


class ProductSerializer(serializers.ModelSerializer):

    category = CategorySerializer(
        read_only=True
    )

    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(is_active=True),
        source='category',
        write_only=True
    )

    images = ProductImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Product

        fields = [
            'id',
            'name',
            'description',
            'price',
            'compare_at_price',
            'stock',
            'category',
            'category_id',
            'images',
            'seller',
            'is_active',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
            'seller'
        ]

    # Field-level validation
    def validate_name(self, value):

        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "Product name must contain at least 3 characters."
            )

        return value

    def validate_price(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "Product price must be greater than zero."
            )

        return value

    # Object-level validation
    def validate(self, attrs):

        price = attrs.get(
            'price',
            self.instance.price if self.instance else None
        )

        compare_at_price = attrs.get(
            'compare_at_price',
            self.instance.compare_at_price
            if self.instance else None
        )

        if compare_at_price is not None:

            if compare_at_price <= price:
                raise serializers.ValidationError({
                    'compare_at_price':
                    'Original price must be greater than selling price.'
                })

        return attrs


class ProductListSerializer(serializers.ModelSerializer):

    category = serializers.StringRelatedField() # returns name from __str__

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'price',
            'stock',
            'category',
        ]
