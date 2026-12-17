
from django.contrib.auth import get_user_model
from rest_framework import serializers

from sellers.models import SellerProfile

from django.db import transaction

User = get_user_model()


class CustomerRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):

        user = User.objects.create_user(
            **validated_data,
            role=User.Role.CUSTOMER
        )

        return user


class SellerRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    business_name = serializers.CharField(
        max_length=200,
        source="seller_profile.business_name"
    )

    phone = serializers.CharField(
        max_length=15,
        source="seller_profile.phone"
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "business_name",
            "phone",
        ]
        read_only_fields = ["id"]


    @transaction.atomic
    def create(self, validated_data):

        seller_data = validated_data.pop("seller_profile")

        business_name = seller_data["business_name"]
        phone = seller_data["phone"]

        user = User.objects.create_user(
            **validated_data,
            role=User.Role.SELLER
        )

        SellerProfile.objects.create(
            user=user,
            business_name=business_name,
            phone=phone,
            is_approved=False
        )

        return user

