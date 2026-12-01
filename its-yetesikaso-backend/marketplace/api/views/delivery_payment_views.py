
from decimal import Decimal
from urllib.parse import quote
from uuid import uuid4

import httpx

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from marketplace.models import DeliveryArrangement


PAYSTACK_INITIALIZE_URL = (
    "https://api.paystack.co/transaction/initialize"
)

PAYSTACK_VERIFY_URL = (
    "https://api.paystack.co/transaction/verify/"
)


def delivery_amount_in_pesewas(arrangement):
    return int(
        arrangement.delivery_fee * Decimal("100")
    )


def verify_delivery_paystack(arrangement_id):
    arrangement = (
        DeliveryArrangement.objects
        .select_related("order")
        .get(pk=arrangement_id)
    )

    if arrangement.payment_status == "paid":
        return True

    if (
        arrangement.payment_method != "paystack_link"
        or arrangement.quotation_status != "accepted"
        or arrangement.accepted_at is None
        or not arrangement.paystack_delivery_reference
        or arrangement.delivery_fee is None
        or arrangement.delivery_fee <= 0
        or arrangement.order.payment_status != "paid"
    ):
        raise ValueError(
            "Delivery payment is not ready for verification."
        )

    if not settings.PAYSTACK_SECRET_KEY:
        raise ValueError(
            "Paystack is not configured."
        )

    reference = arrangement.paystack_delivery_reference

    response = httpx.get(
        PAYSTACK_VERIFY_URL + quote(reference, safe=""),
        headers={
            "Authorization":
                f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        },
        timeout=15.0,
    )

    response.raise_for_status()

    result = response.json()
    data = result.get("data") or {}

    if not result.get("status"):
        return False

    if data.get("status") != "success":
        return False

    metadata = data.get("metadata") or {}

    if not isinstance(metadata, dict):
        raise ValueError(
            "Invalid Paystack delivery metadata."
        )

    if (
        data.get("reference") != reference
        or data.get("currency") != "GHS"
        or data.get("amount") !=
            delivery_amount_in_pesewas(arrangement)
        or metadata.get("payment_type") != "fafameso_delivery"
        or str(metadata.get("delivery_arrangement_id")) !=
            str(arrangement.pk)
        or metadata.get("order_reference") !=
            arrangement.order.order_reference
    ):
        raise ValueError(
            "Paystack delivery payment details do not match."
        )

    with transaction.atomic():
        locked = (
            DeliveryArrangement.objects
            .select_for_update()
            .select_related("order")
            .get(pk=arrangement.pk)
        )

        if locked.payment_status == "paid":
            return True

        if (
            locked.paystack_delivery_reference != reference
            or locked.payment_method != "paystack_link"
            or locked.quotation_status != "accepted"
            or locked.order.payment_status != "paid"
            or locked.delivery_fee != arrangement.delivery_fee
        ):
            raise ValueError(
                "Delivery payment details changed."
            )

        locked.payment_status = "paid"
        locked.payment_confirmed_at = timezone.now()

        locked.save(
            update_fields=[
                "payment_status",
                "payment_confirmed_at",
                "updated_at",
            ]
        )

    return True


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_delivery_payment(request, order_reference):
    if not settings.PAYSTACK_SECRET_KEY:
        return Response(
            {"error": "Payment service is unavailable."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    with transaction.atomic():
        arrangement = get_object_or_404(
            DeliveryArrangement.objects
            .select_for_update()
            .select_related("order", "order__buyer"),
            order__order_reference=order_reference,
            order__buyer=request.user,
        )

        if (
            arrangement.order.payment_status != "paid"
            or arrangement.quotation_status != "accepted"
            or arrangement.accepted_at is None
            or arrangement.payment_method != "paystack_link"
            or arrangement.delivery_fee is None
            or arrangement.delivery_fee <= 0
            or arrangement.dispatch_status != "pending"
        ):
            return Response(
                {
                    "error":
                        "Delivery is not ready for online payment."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if arrangement.payment_status == "paid":
            return Response(
                {"error": "Delivery is already paid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if arrangement.paystack_delivery_url:
            return Response({
                "authorization_url":
                    arrangement.paystack_delivery_url,
            })

        if arrangement.paystack_delivery_reference:
            return Response(
                {
                    "error":
                        "A delivery payment was already initiated. "
                        "Please contact support if the link is unavailable."
                },
                status=status.HTTP_409_CONFLICT,
            )

        reference = (
            f"YTD-{arrangement.pk}-{uuid4().hex[:16]}"
        )

        callback_url = (
            f"{settings.FRONTEND_URL.rstrip('/')}"
            f"/orders/{quote(order_reference, safe='')}"
            "?delivery_payment=returned"
        )

        payload = {
            "email": arrangement.order.buyer.email,
            "amount":
                delivery_amount_in_pesewas(arrangement),
            "currency": "GHS",
            "reference": reference,
            "callback_url": callback_url,
            "metadata": {
                "payment_type": "fafameso_delivery",
                "delivery_arrangement_id": arrangement.pk,
                "order_reference": order_reference,
            },
        }

        try:
            response = httpx.post(
                PAYSTACK_INITIALIZE_URL,
                headers={
                    "Authorization":
                        f"Bearer {settings.PAYSTACK_SECRET_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=15.0,
            )
            result = response.json()
        except (httpx.HTTPError, ValueError):
            return Response(
                {
                    "error":
                        "Unable to initialize delivery payment."
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        if (
            response.status_code >= 400
            or not result.get("status")
        ):
            return Response(
                {"error": "Delivery payment initialization failed."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        data = result.get("data") or {}

        authorization_url = data.get("authorization_url")

        if (
            data.get("reference") != reference
            or not isinstance(authorization_url, str)
            or not authorization_url.startswith(
                "https://checkout.paystack.com/"
            )
        ):
            return Response(
                {"error": "Invalid Paystack payment response."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        arrangement.paystack_delivery_reference = reference
        arrangement.paystack_delivery_url = authorization_url

        arrangement.save(
            update_fields=[
                "paystack_delivery_reference",
                "paystack_delivery_url",
                "updated_at",
            ]
        )

    return Response({
        "authorization_url": authorization_url,
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def verify_delivery_payment(request, order_reference):
    arrangement = get_object_or_404(
        DeliveryArrangement.objects.select_related("order"),
        order__order_reference=order_reference,
        order__buyer=request.user,
    )

    try:
        verified = verify_delivery_paystack(arrangement.pk)
    except (httpx.HTTPError, ValueError):
        return Response(
            {"error": "Unable to verify delivery payment."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not verified:
        return Response(
            {
                "error":
                    "Delivery payment has not been confirmed yet."
            },
            status=status.HTTP_409_CONFLICT,
        )

    return Response({
        "message": "Delivery payment verified.",
        "payment_status": "paid",
    })
