
import logging

import resend

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
    throttle_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle

from marketplace.models import SellerEnquiry
from marketplace.serializers import SellerEnquirySerializer


logger = logging.getLogger(__name__)


class SellerEnquiryThrottle(SimpleRateThrottle):
    scope = "seller_enquiry"
    rate = "10/hour"

    def get_cache_key(self, request, view):
        identifier = self.get_ident(request)

        return self.cache_format % {
            "scope": self.scope,
            "ident": identifier,
        }


def send_seller_enquiry_notification(enquiry):
    recipient = getattr(
        settings,
        "SELLER_ENQUIRY_NOTIFICATION_EMAIL",
        "",
    ).strip()

    api_key = getattr(
        settings,
        "RESEND_API_KEY",
        "",
    )

    from_email = getattr(
        settings,
        "RESEND_FROM_EMAIL",
        "",
    )

    if not recipient or not api_key or not from_email:
        logger.warning(
            "Seller enquiry email is not configured. "
            "Enquiry ID: %s",
            enquiry.pk,
        )
        return

    body = (
        "A new seller enquiry has been submitted on Yetesikaso.\n\n"
        f"Enquiry ID: {enquiry.pk}\n"
        f"Name: {enquiry.full_name}\n"
        f"Email: {enquiry.email}\n"
        f"Phone: {enquiry.phone or 'Not provided'}\n"
        f"Category: {enquiry.get_inquiry_type_display()}\n\n"
        "Message:\n"
        f"{enquiry.message}\n\n"
        "View this enquiry in Django Admin."
    )

    resend.api_key = api_key

    try:
        result = resend.Emails.send(
            {
                "from": from_email,
                "to": [recipient],
                "reply_to": enquiry.email,
                "subject": (
                    f"New Yetesikaso Seller Enquiry #{enquiry.pk}"
                ),
                "text": body,
            }
        )

        email_id = (
            result.get("id")
            if isinstance(result, dict)
            else getattr(result, "id", None)
        )

        if not email_id:
            raise ValueError(
                "Resend did not return an email ID."
            )

        enquiry.notification_sent_at = timezone.now()

        enquiry.save(
            update_fields=[
                "notification_sent_at",
                "updated_at",
            ]
        )

        logger.info(
            "Seller enquiry notification accepted by Resend. "
            "Enquiry ID: %s",
            enquiry.pk,
        )

    except Exception:
        logger.exception(
            "Failed to send seller enquiry notification. "
            "Enquiry ID: %s",
            enquiry.pk,
        )

@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([SellerEnquiryThrottle])
def submit_seller_enquiry(request):
    serializer = SellerEnquirySerializer(
        data=request.data,
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    data = serializer.validated_data

    enquiry = SellerEnquiry.objects.create(
        full_name=data["full_name"],
        email=data["email"],
        phone=data.get("phone", ""),
        inquiry_type=data["inquiry_type"],
        message=data["message"],
    )

    transaction.on_commit(
        lambda: send_seller_enquiry_notification(enquiry)
    )

    return Response(
        {
            "message": "Your enquiry has been received successfully.",
        },
        status=status.HTTP_201_CREATED,
    )
