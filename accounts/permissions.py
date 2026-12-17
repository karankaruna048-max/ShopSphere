from rest_framework.permissions import BasePermission
from accounts.models import User


class IsSeller(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.SELLER
        )


class IsCustomer(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.CUSTOMER
        )


class IsApprovedSeller(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        if user.role != User.Role.SELLER:
            return False

        return getattr(
            user,
            "seller_profile",
            None
        ) is not None and user.seller_profile.is_approved


class IsAdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if request.method in ["GET", "HEAD", "OPTIONS"]:
            return True

        return (
            request.user.is_authenticated
            and request.user.is_staff
        )