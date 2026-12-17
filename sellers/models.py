from django.db import models
from django.conf import settings

# Create your models here.

class SellerProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seller_profile"
    )

    business_name = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    is_approved = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.business_name
