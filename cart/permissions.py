
from rest_framework.permissions import BasePermission


class IsCartOwner(BasePermission):

    def has_object_permission(self, request, view, obj):

        if hasattr(obj, "cart"):
            return obj.cart.user == request.user

        return obj.user == request.user

class IsCustomer(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == "CUSTOMER"
        )