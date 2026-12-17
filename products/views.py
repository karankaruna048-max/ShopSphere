from rest_framework.viewsets import ModelViewSet
from .models import Product,Category,ProductImage
from .serializers import ProductSerializer,CategorySerializer,ProductImageSerializer,ProductListSerializer

from rest_framework.decorators import action
from rest_framework.response import Response
from .permissions import IsAdminOrSellerOwner

from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend

from .filters import ProductFilter
from .pagination import ProductPagination

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    permission_classes = [IsAdminOrSellerOwner]

    pagination_class = ProductPagination


    serializer_class = CategorySerializer


class ProductViewSet(ModelViewSet):

    serializer_class = ProductSerializer

    permission_classes = [IsAdminOrSellerOwner]

    # Filtering, searching and ordering
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    filterset_class = ProductFilter

    search_fields = [
        "name",
        "description",
        "category__name"
    ]

    ordering_fields = [
        "price",
        "created_at",
        "name"
    ]

    ordering = ["-created_at"]

    def get_queryset(self):

        user = self.request.user

        if user.is_authenticated and user.is_staff:
            queryset = Product.objects.all()

        elif (
            user.is_authenticated
            and user.role == "SELLER"
        ):
            queryset = Product.objects.filter(
                seller=user
            )

        else:
            queryset = Product.objects.filter(
                is_active=True
            )

        return queryset.select_related(
            "category"
        ).prefetch_related(
            "images"
        )

    def perform_create(self, serializer):

        serializer.save(
            seller=self.request.user
        )

    def get_serializer_class(self):

        if self.action == "list":
            return ProductListSerializer

        return ProductSerializer

    @action(
        detail=False,
        methods=["get"],
        url_path="low-stock"
    )
    def low_stock(self, request):

        products = self.get_queryset().filter(
            stock__lte=5
        )

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["get"],
        url_path="inventory"
    )
    def inventory(self, request, pk=None):

        product = self.get_object()

        data = {
            "product_id": product.id,
            "product_name": product.name,
            "available_stock": product.stock,
            "is_available": product.stock > 0,
        }

        return Response(data)

class ProductImageViewSet(ModelViewSet):
    queryset = ProductImage.objects.select_related('product').all()
    serializer_class = ProductImageSerializer