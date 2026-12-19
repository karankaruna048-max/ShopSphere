
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .serializers import CouponApplySerializer
from .services import calculate_coupon_discount


class CouponApplyAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = CouponApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = calculate_coupon_discount(
                coupon_code=serializer.validated_data["coupon_code"],
                user=request.user,
                order_amount=serializer.validated_data["order_amount"]
            )

            return Response({
                "message": "Coupon applied successfully.",
                "coupon_code": result["coupon"].code,
                "discount_amount": result["discount_amount"],
                "final_amount": result["final_amount"]
            }, status=status.HTTP_200_OK)

        except ValueError as error:
            return Response({
                "message": str(error)
            }, status=status.HTTP_400_BAD_REQUEST)
