from rest_framework import serializers
from .models import SellerProfile


class SellerProfileSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True
    )

    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = SellerProfile

        fields = [
            "id",
            "username",
            "email",
            "business_name",
            "phone",
            "is_approved",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "username",
            "email",
            "is_approved",
            "created_at",
        ]