
import razorpay

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def get_razorpay_client():

    if not settings.RAZORPAY_KEY_ID:
        raise ImproperlyConfigured(
            "Razorpay Key ID is missing."
        )

    if not settings.RAZORPAY_KEY_SECRET:
        raise ImproperlyConfigured(
            "Razorpay Secret is missing."
        )

    return razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )




def get_razorpay_key_id():
    if not settings.RAZORPAY_KEY_ID:
        raise ImproperlyConfigured(
            "Razorpay Key ID is missing."
        )

    return settings.RAZORPAY_KEY_ID