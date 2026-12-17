
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    CustomerRegistrationView,
    SellerRegistrationView,
    LogoutView
)

urlpatterns = [

    path(
        "register/customer/",
        CustomerRegistrationView.as_view(),
        name="customer-register"
    ),

    path(
        "register/seller/",
        SellerRegistrationView.as_view(),
        name="seller-register"
    ),

    path(
        "login/",
        TokenObtainPairView.as_view(),
        name="token-obtain-pair"
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh"
    ),

    path(
    "logout/",
    LogoutView.as_view(),
    name="logout"
),

]
