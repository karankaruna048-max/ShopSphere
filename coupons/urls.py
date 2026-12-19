
from django.urls import path
from .views import CouponApplyAPIView

urlpatterns = [
    path(
        "apply/",
        CouponApplyAPIView.as_view(),
        name="coupon-apply"
    ),
]
