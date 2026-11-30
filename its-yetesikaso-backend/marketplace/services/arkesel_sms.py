import logging

import requests
from django.conf import settings


logger = logging.getLogger(__name__)

ARKESEL_SMS_URL = "https://sms.arkesel.com/api/v2/sms/send"


class ArkeselError(Exception):
    pass


def send_sms(
    recipient: str,
    message: str,
) -> bool:
    api_key = getattr(
        settings,
        "ARKESEL_API_KEY",
        None,
    )

    sender_id = getattr(
        settings,
        "ARKESEL_SENDER_ID",
        "",
    )

    if not api_key:
        raise ArkeselError(
            "SMS service is not configured"
        )

    if not sender_id:
        raise ArkeselError(
            "SMS sender ID is not configured"
        )

    payload = {
        "sender": sender_id,
        "message": message,
        "recipients": [recipient],
    }

    headers = {
        "api-key": api_key,
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            ARKESEL_SMS_URL,
            json=payload,
            headers=headers,
            timeout=15,
        )

        response.raise_for_status()

    except requests.RequestException:
        logger.exception(
            "Arkesel SMS request failed"
        )

        raise ArkeselError(
            "Unable to send verification SMS"
        ) from None

    try:
        result = response.json()
    except ValueError:
        raise ArkeselError(
            "Invalid response from SMS provider"
        ) from None

    if (
        not isinstance(result, dict)
        or result.get("status") != "success"
    ):
        raise ArkeselError(
            "SMS provider did not accept the message"
        )

    return True