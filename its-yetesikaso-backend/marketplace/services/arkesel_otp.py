import logging
import re
from typing import Literal

import requests

from django.conf import settings


logger = logging.getLogger(__name__)

ARKESEL_OTP_URL = "https://sms.arkesel.com/api/otp"

OTPResult = Literal[
    "verified",
    "invalid",
    "expired",
]


class ArkeselOTPError(Exception):
    pass


def normalize_ghana_mobile(phone: str) -> str:
    """
    Convert Ghanaian mobile numbers to 233XXXXXXXXX.

    Accepts:
        0244000000
        244000000
        233244000000
        +233244000000
    """
    value = str(phone or "").strip()

    if not re.fullmatch(r"[+0-9()\s-]+", value):
        raise ValueError(
            "Enter a valid Ghanaian mobile number."
        )

    digits = re.sub(r"\D", "", value)

    if digits.startswith("00"):
        digits = digits[2:]

    if len(digits) == 10 and digits.startswith("0"):
        digits = "233" + digits[1:]

    elif len(digits) == 9 and digits[0] in "25":
        digits = "233" + digits

    if not re.fullmatch(r"233[25]\d{8}", digits):
        raise ValueError(
            "Enter a valid Ghanaian mobile number."
        )

    return digits


def _otp_request(
    endpoint: str,
    payload: dict,
) -> dict:
    api_key = getattr(
        settings,
        "ARKESEL_API_KEY",
        "",
    )

    if not api_key:
        raise ArkeselOTPError(
            "Phone verification is not configured."
        )

    try:
        response = requests.post(
            f"{ARKESEL_OTP_URL}/{endpoint}",
            json=payload,
            headers={
                "api-key": api_key,
                "Content-Type": "application/json",
            },
            timeout=15,
        )

        response.raise_for_status()
        result = response.json()

    except (requests.RequestException, ValueError):
        logger.exception(
            "Arkesel OTP request failed."
        )

        raise ArkeselOTPError(
            "Phone verification is temporarily unavailable."
        ) from None

    if not isinstance(result, dict):
        raise ArkeselOTPError(
            "Invalid response from verification provider."
        )

    return result


def send_buyer_otp(
    phone: str,
) -> str | None:
    number = normalize_ghana_mobile(phone)

    sender_id = getattr(
        settings,
        "ARKESEL_SENDER_ID",
        "",
    )

    if not sender_id:
        raise ArkeselOTPError(
            "SMS sender ID is not configured."
        )

    result = _otp_request(
        "generate",
        {
            "expiry": 5,
            "length": 6,
            "medium": "sms",
            "message": (
                "Your Yetesikaso verification code is "
                "%otp_code%. It expires in 5 minutes."
            ),
            "number": number,
            "sender_id": sender_id,
            "type": "numeric",
        },
    )

    if str(result.get("code")) != "1000":
        logger.warning(
            "Arkesel OTP generation rejected: %s",
            result.get("code"),
        )

        raise ArkeselOTPError(
            "Unable to send verification code."
        )

    ussd_code = result.get("ussd_code")

    return (
        ussd_code
        if isinstance(ussd_code, str)
        else None
    )


def verify_buyer_otp(
    phone: str,
    code: str,
) -> OTPResult:
    number = normalize_ghana_mobile(phone)

    code = str(code or "").strip()

    if not re.fullmatch(r"\d{6}", code):
        return "invalid"

    result = _otp_request(
        "verify",
        {
            "number": number,
            "code": code,
        },
    )

    response_code = str(
        result.get("code", "")
    )

    if response_code == "1100":
        return "verified"

    if response_code == "1104":
        return "invalid"

    if response_code == "1105":
        return "expired"

    logger.warning(
        "Arkesel OTP verification failed: %s",
        response_code,
    )

    raise ArkeselOTPError(
        "Unable to verify the code right now."
    )