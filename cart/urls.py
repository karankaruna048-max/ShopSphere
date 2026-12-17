
from rest_framework.routers import DefaultRouter

from .views import (
    CartViewSet,
    CartItemViewSet,
    WishlistViewSet
)

router = DefaultRouter()

router.register("cart", CartViewSet, basename="cart")
router.register("cart-items", CartItemViewSet, basename="cart-items")
router.register("wishlist", WishlistViewSet, basename="wishlist")

urlpatterns = router.urls
