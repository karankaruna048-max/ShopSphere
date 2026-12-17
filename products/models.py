from django.db import models
from django.conf import settings
# Create your models here.
class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    slug = models.SlugField(
        max_length=170,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now= True
    )

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'

    def __str__(self):
      return self.name


class Product(models.Model):

    name = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    compare_at_price = models.DecimalField(
       max_digits=10,
       decimal_places=2,
       null=True,
       blank=True
    )

    stock = models.PositiveIntegerField(
        default=0
    )

    category = models.ForeignKey(
        Category,
        related_name='products',
        on_delete=models.PROTECT
    )

    seller = models.ForeignKey(
      settings.AUTH_USER_MODEL,
      on_delete=models.PROTECT,
      related_name="products",
      null=True,
      blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
      return self.name


class ProductImage(models.Model):

   product = models.ForeignKey(
      Product,
      on_delete = models.CASCADE,
      related_name = 'images'
   )

   image = models.ImageField(
      upload_to = 'products/%Y/%m/'
   )

   alt_text = models.CharField(
      max_length=100,
      blank= True
   )

   is_primary = models.BooleanField(
      default=False
   )

   created_at = models.DateTimeField(
      auto_now_add=True
   )

   class Meta:
      ordering = ['-is_primary','created_at']

   def __str__(self):
       return f"{self.product.name} - Image {self.id}"
