from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import SellerProfile
from .serializers import SellerProfileSerializer


class SellerViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = SellerProfile.objects.select_related(
        "user"
    ).all()

    serializer_class = SellerProfileSerializer

    permission_classes = [IsAdminUser]

    @action(
        detail=True,
        methods=["post"],
        url_path="approve"
    )
    def approve(self, request, pk=None):

        seller = self.get_object()

        seller.is_approved = True

        seller.save(update_fields=["is_approved"])

        return Response({
            "message": "Seller approved successfully.",
            "seller_id": seller.id,
            "is_approved": seller.is_approved
        })

    @action(
        detail=True,
        methods=["post"],
        url_path="reject"
    )
    def reject(self, request, pk=None):

        seller = self.get_object()

        seller.is_approved = False

        seller.save(update_fields=["is_approved"])

        return Response({
            "message": "Seller approval revoked.",
            "seller_id": seller.id,
            "is_approved": seller.is_approved
        })