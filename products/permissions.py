from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrSellerOwner(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        if user.is_staff:
            return True

        return (
            user.role == "SELLER"
            and getattr(
                user,
                "seller_profile",
                None
            ) is not None
            and user.seller_profile.is_approved
        )

    def has_object_permission(self, request, view, obj):

        user = request.user

        if user.is_staff:
            return True

        return obj.seller_id == user.id