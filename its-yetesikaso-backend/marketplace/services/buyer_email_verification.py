import logging

from html import escape
from urllib.parse import urlencode

import resend

from django.conf import settings
from django.core import signing


logger = logging.getLogger(__name__)

BUYER_EMAIL_TOKEN_SALT = (
    "yetesikaso.buyer.email-verification.v1"
)

BUYER_EMAIL_TOKEN_MAX_AGE = 72 * 60 * 60


class BuyerEmailVerificationError(Exception):
    pass


class BuyerEmailDeliveryError(Exception):
    pass


def create_buyer_email_token(user) -> str:
    if not user.pk or not user.email:
        raise BuyerEmailVerificationError(
            "Cannot generate an email verification link."
        )

    return signing.dumps(
        {
            "user_id": user.pk,
            "email": user.email.lower(),
        },
        salt=BUYER_EMAIL_TOKEN_SALT,
    )


def read_buyer_email_token(token: str) -> dict:
    if (
        not isinstance(token, str)
        or not token
        or len(token) > 4096
    ):
        raise BuyerEmailVerificationError(
            "Invalid email verification link."
        )

    try:
        payload = signing.loads(
            token,
            salt=BUYER_EMAIL_TOKEN_SALT,
            max_age=BUYER_EMAIL_TOKEN_MAX_AGE,
        )

    except signing.SignatureExpired:
        raise BuyerEmailVerificationError(
            "This verification link has expired."
        ) from None

    except signing.BadSignature:
        raise BuyerEmailVerificationError(
            "Invalid email verification link."
        ) from None

    if (
        not isinstance(payload, dict)
        or type(payload.get("user_id")) is not int
        or not isinstance(payload.get("email"), str)
    ):
        raise BuyerEmailVerificationError(
            "Invalid email verification link."
        )

    return payload


def send_buyer_confirmation_email(
    user,
    return_to: str | None = None,
) -> bool:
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

    frontend_url = getattr(
        settings,
        "FRONTEND_URL",
        "",
    )

    if not api_key or not from_email or not frontend_url:
        raise BuyerEmailDeliveryError(
            "Email verification service is not configured."
        )

    token = create_buyer_email_token(user)

    query_params = {"token": token}

    # Only allow internal Yetesikaso destinations.
    if (
        isinstance(return_to, str)
        and len(return_to) <= 2048
        and return_to.startswith("/")
        and not return_to.startswith("//")
        and "\\" not in return_to
        and not any(
            ord(character) < 32 or ord(character) == 127
            for character in return_to
        )
    ):
        query_params["returnTo"] = return_to

    verification_url = (
        f"{frontend_url.rstrip('/')}"
        f"/verify-buyer-email?"
        f"{urlencode(query_params)}"
    )

    safe_name = escape(
        user.first_name or "there"
    )

    safe_url = escape(
        verification_url,
        quote=True,
    )

    resend.api_key = api_key

    try:
        resend.Emails.send(
            {
                "from": from_email,
                "to": [user.email],
                "subject": (
                    "Confirm your Yetesikaso email address"
                ),
                "html": f"""
                    <div style="
                        font-family:Arial,sans-serif;
                        max-width:600px;
                        margin:0 auto;
                        padding:32px;
                        color:#111827;
                    ">
                        <h1 style="
                            font-size:28px;
                            margin-bottom:20px;
                        ">
                            Welcome to Yetesikaso!
                        </h1>

                        <p>Hi {safe_name},</p>

                        <p style="line-height:1.7;">
                            You're almost ready to start
                            using Yetesikaso.
                            Please confirm your email
                            address to activate your
                            Yetesikaso account.
                        </p>

                        <p style="margin:32px 0;">
                            <a
                                href="{safe_url}"
                                style="
                                    display:inline-block;
                                    padding:15px 26px;
                                    background:#b6ff3b;
                                    color:#111827;
                                    text-decoration:none;
                                    font-weight:700;
                                    border-radius:12px;
                                "
                            >
                                Verify Email Address
                            </a>
                        </p>

                        <p style="line-height:1.7;">
                            This confirmation link
                            expires in 72 hours.
                        </p>

                        <p style="
                            color:#6b7280;
                            font-size:14px;
                            line-height:1.6;
                        ">
                            If you didn't create a
                            Yetesikaso account,
                            you can ignore this email.
                        </p>

                        <p style="
                            margin-top:32px;
                            border-top:1px solid #e5e7eb;
                            padding-top:20px;
                            color:#6b7280;
                            font-size:13px;
                        ">
                            Yetesikaso — Choose · Verify · Pay
                        </p>
                    </div>
                """,
            }
        )

    except Exception as exc:
        logger.warning(
            "Buyer confirmation email failed for "
            "user ID %s: %s",
            user.pk,
            type(exc).__name__,
        )

        raise BuyerEmailDeliveryError(
            "Unable to send confirmation email."
        ) from None

    return True
