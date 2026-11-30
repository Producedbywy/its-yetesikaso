import hashlib
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework import serializers, status
from rest_framework.decorators import (
    api_view,
    permission_classes,
    throttle_classes,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle

from marketplace.models import (
    BuyerRegistration,
    SellerProfile,
)
from marketplace.services.arkesel_otp import (
    ArkeselOTPError,
    normalize_ghana_mobile,
    send_buyer_otp,
    verify_buyer_otp,
)

from marketplace.services.buyer_email_verification import (
    BuyerEmailDeliveryError,
    BuyerEmailVerificationError,
    read_buyer_email_token,
    send_buyer_confirmation_email,
)


class BuyerRegistrationStartSerializer(serializers.Serializer):
    first_name = serializers.CharField(
        max_length=150,
        trim_whitespace=True,
    )

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    phone = serializers.CharField(
        max_length=30,
    )

    terms_accepted = serializers.BooleanField()

    registration_intent = serializers.ChoiceField(
        choices=BuyerRegistration.REGISTRATION_INTENT_CHOICES,
        default="buyer",
        required=False,
    )

    # Honeypot field for automated submissions.
    website = serializers.CharField(
        required=False,
        allow_blank=True,
        write_only=True,
    )

    def validate_email(self, value):
        return value.strip().lower()

    def validate_phone(self, value):
        try:
            return normalize_ghana_mobile(value)
        except ValueError as exc:
            raise serializers.ValidationError(
                str(exc)
            ) from exc

    def validate_terms_accepted(self, value):
        if value is not True:
            raise serializers.ValidationError(
                "You must accept the terms to register."
            )

        return value

class BuyerRegistrationStartThrottle(SimpleRateThrottle):
    scope = "buyer-registration-start"
    rate = "5/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request),
        }


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([BuyerRegistrationStartThrottle])
def start_buyer_registration(request):
    if not getattr(
        settings,
        "BUYER_REGISTRATION_ENABLED",
        False,
    ):
        return Response(
            {
                "error": (
                    "Buyer phone verification is "
                    "not available yet."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    serializer = BuyerRegistrationStartSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    data = serializer.validated_data

    if data.get("website"):
        return Response(
            {
                "message": (
                    "Registration request received."
                )
            },
            status=status.HTTP_202_ACCEPTED,
        )

    first_name = data["first_name"]
    email = data["email"]
    password = data["password"]
    phone = data["phone"]

    if User.objects.filter(
        email__iexact=email
    ).exists():
        return Response(
            {
                "error": (
                    "An account with this email "
                    "already exists."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if BuyerRegistration.objects.filter(
        phone=phone
    ).exists():
        return Response(
            {
                "error": (
                    "This phone number is already "
                    "associated with a registration."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Generate a consistent internal username.
    # Buyers will log in using their email address.
    email_hash = hashlib.sha256(
        email.encode("utf-8")
    ).hexdigest()[:32]

    username = f"buyer_{email_hash}"

    candidate = User(
        username=username,
        email=email,
        first_name=first_name,
    )

    try:
        validate_password(
            password,
            user=candidate,
        )
    except DjangoValidationError as exc:
        return Response(
            {"password": exc.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    now = timezone.now()

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                password=password,
                is_active=False,
            )

            SellerProfile.objects.create(
                user=user,
                role="user",
                display_name=first_name,
                phone=phone,
                onboarding_completed=True,
            )

            BuyerRegistration.objects.create(
                user=user,
                phone=phone,
                registration_intent=data["registration_intent"],
                terms_accepted_at=now,
                otp_sent_at=now,
                otp_window_started_at=now,
                otp_send_count=1,
            )

            # The SMS provider generates and stores
            # the verification code.
            send_buyer_otp(phone)

    except ArkeselOTPError:
        return Response(
            {
                "error": (
                    "We couldn't send the verification "
                    "code. Please try again later."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    except IntegrityError:
        return Response(
            {
                "error": (
                    "Unable to create this registration. "
                    "Please review your details."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {
            "message": (
                "A verification code has been "
                "requested for your phone."
            ),
            "phone": phone,
        },
        status=status.HTTP_201_CREATED,
    )

# =========================
# Buyer Phone Verification
# =========================

class BuyerPhoneVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()

    code = serializers.RegexField(
        regex=r"^\d{6}$",
        max_length=6,
        min_length=6,
        error_messages={
            "invalid": "Enter a valid six-digit code.",
        },
    )

    def validate_email(self, value):
        return value.strip().lower()


class BuyerPhoneVerificationThrottle(SimpleRateThrottle):
    scope = "buyer-phone-verification"
    rate = "15/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request),
        }


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([BuyerPhoneVerificationThrottle])
def verify_buyer_phone(request):
    if not getattr(
        settings,
        "BUYER_REGISTRATION_ENABLED",
        False,
    ):
        return Response(
            {
                "error": (
                    "Buyer phone verification is "
                    "not available yet."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    serializer = BuyerPhoneVerificationSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = serializer.validated_data["email"]
    code = serializer.validated_data["code"]

    now = timezone.now()

    try:
        with transaction.atomic():
            registration = (
                BuyerRegistration.objects
                .select_for_update()
                .select_related("user")
                .get(
                    user__email__iexact=email,
                )
            )

            if registration.phone_verified_at:
                return Response(
                    {
                        "message": (
                            "Phone number is already verified."
                        )
                    },
                    status=status.HTTP_200_OK,
                )

            if registration.user.is_active:
                return Response(
                    {
                        "error": (
                            "This registration is no longer pending."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if (
                registration.otp_sent_at is None
                or registration.otp_sent_at
                < now - timedelta(minutes=5)
            ):
                return Response(
                    {
                        "error": (
                            "Your verification code has expired. "
                            "Please request a new code."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if registration.otp_attempts >= 5:
                return Response(
                    {
                        "error": (
                            "Too many incorrect attempts. "
                            "Please request a new code."
                        )
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

            result = verify_buyer_otp(
                registration.phone,
                code,
            )

            if result == "verified":
                registration.phone_verified_at = now
                registration.otp_attempts = 0

                registration.save(
                    update_fields=[
                        "phone_verified_at",
                        "otp_attempts",
                        "updated_at",
                    ]
                )

                return Response(
                    {
                        "message": (
                            "Phone number verified successfully."
                        ),
                        "phone_verified": True,
                    },
                    status=status.HTTP_200_OK,
                )

            registration.otp_attempts += 1

            registration.save(
                update_fields=[
                    "otp_attempts",
                    "updated_at",
                ]
            )

            if result == "expired":
                message = (
                    "Your verification code has expired. "
                    "Please request a new code."
                )
            else:
                message = (
                    "Incorrect verification code. "
                    "Please try again."
                )

            return Response(
                {"error": message},
                status=status.HTTP_400_BAD_REQUEST,
            )

    except BuyerRegistration.DoesNotExist:
        return Response(
            {
                "error": (
                    "No pending registration was found "
                    "for these details."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    except ArkeselOTPError:
        return Response(
            {
                "error": (
                    "Unable to verify your code right now. "
                    "Please try again later."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

# =========================
# Resend Buyer Verification OTP
# =========================

class BuyerOTPResendSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        return value.strip().lower()


class BuyerOTPResendThrottle(SimpleRateThrottle):
    scope = "buyer-otp-resend"
    rate = "5/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request),
        }


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([BuyerOTPResendThrottle])
def resend_buyer_otp(request):
    if not getattr(
        settings,
        "BUYER_REGISTRATION_ENABLED",
        False,
    ):
        return Response(
            {
                "error": (
                    "Buyer phone verification is "
                    "not available yet."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    serializer = BuyerOTPResendSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = serializer.validated_data["email"]
    now = timezone.now()

    generic_message = (
        "If your registration is pending and "
        "another code can be sent, we will "
        "send it to your registered phone."
    )

    try:
        with transaction.atomic():
            registration = (
                BuyerRegistration.objects
                .select_for_update()
                .select_related("user")
                .get(
                    user__email__iexact=email,
                )
            )

            if (
                registration.user.is_active
                or registration.phone_verified_at
            ):
                return Response(
                    {"message": generic_message},
                    status=status.HTTP_202_ACCEPTED,
                )

            # Allow at least 60 seconds between SMS requests.
            if (
                registration.otp_sent_at
                and registration.otp_sent_at
                > now - timedelta(seconds=60)
            ):
                return Response(
                    {
                        "error": (
                            "Please wait at least one minute "
                            "before requesting another code."
                        )
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

            # Reset the hourly counter after one hour.
            window_start = (
                registration.otp_window_started_at
            )

            if (
                window_start is None
                or window_start
                <= now - timedelta(hours=1)
            ):
                registration.otp_window_started_at = now
                registration.otp_send_count = 0

            # Maximum three SMS requests per hour,
            # including the original registration SMS.
            if registration.otp_send_count >= 3:
                return Response(
                    {
                        "error": (
                            "You've reached the hourly "
                            "verification limit. "
                            "Please try again later."
                        )
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

            send_buyer_otp(
                registration.phone
            )

            registration.otp_sent_at = now
            registration.otp_send_count += 1
            registration.otp_attempts = 0

            registration.save(
                update_fields=[
                    "otp_sent_at",
                    "otp_window_started_at",
                    "otp_send_count",
                    "otp_attempts",
                    "updated_at",
                ]
            )

    except BuyerRegistration.DoesNotExist:
        # Avoid confirming whether an email
        # address belongs to a pending account.
        return Response(
            {"message": generic_message},
            status=status.HTTP_202_ACCEPTED,
        )

    except ArkeselOTPError:
        return Response(
            {
                "error": (
                    "Unable to resend the verification "
                    "code right now. Please try later."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response(
        {"message": generic_message},
        status=status.HTTP_202_ACCEPTED,
    )

# =========================
# Send Buyer Email Confirmation
# =========================

class BuyerEmailRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        return value.strip().lower()


class BuyerEmailSendThrottle(SimpleRateThrottle):
    scope = "buyer-email-confirmation"
    rate = "5/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request),
        }


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([BuyerEmailSendThrottle])
def send_buyer_email_confirmation(request):
    if not getattr(
        settings,
        "BUYER_REGISTRATION_ENABLED",
        False,
    ):
        return Response(
            {
                "error": (
                    "Buyer email verification is "
                    "not available yet."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    serializer = BuyerEmailRequestSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    email = serializer.validated_data["email"]
    return_to = request.data.get("return_to")
    now = timezone.now()

    generic_message = (
        "If your registration is eligible for "
        "email confirmation, a verification link "
        "will be sent to your email address."
    )

    try:
        with transaction.atomic():
            registration = (
                BuyerRegistration.objects
                .select_for_update()
                .select_related("user")
                .get(
                    user__email__iexact=email,
                )
            )

            # Email confirmation is only available
            # after successful phone verification.
            if (
                not registration.phone_verified_at
                or registration.email_verified_at
                or registration.user.is_active
            ):
                return Response(
                    {"message": generic_message},
                    status=status.HTTP_202_ACCEPTED,
                )

            # Minimum 60 seconds between emails.
            if (
                registration.email_sent_at
                and registration.email_sent_at
                > now - timedelta(seconds=60)
            ):
                return Response(
                    {
                        "error": (
                            "Please wait at least one minute "
                            "before requesting another email."
                        )
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

            # Reset the hourly counter when needed.
            window_start = (
                registration.email_window_started_at
            )

            if (
                window_start is None
                or window_start
                <= now - timedelta(hours=1)
            ):
                registration.email_window_started_at = now
                registration.email_send_count = 0

            if registration.email_send_count >= 3:
                return Response(
                    {
                        "error": (
                            "You've reached the email "
                            "verification limit. "
                            "Please try again later."
                        )
                    },
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                )

            send_buyer_confirmation_email(
                registration.user,
                return_to=return_to,
            )

            registration.email_sent_at = now
            registration.email_send_count += 1

            registration.save(
                update_fields=[
                    "email_sent_at",
                    "email_window_started_at",
                    "email_send_count",
                    "updated_at",
                ]
            )

    except BuyerRegistration.DoesNotExist:
        return Response(
            {"message": generic_message},
            status=status.HTTP_202_ACCEPTED,
        )

    except BuyerEmailDeliveryError:
        return Response(
            {
                "error": (
                    "Unable to send the confirmation "
                    "email right now. Please try later."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    return Response(
        {"message": generic_message},
        status=status.HTTP_202_ACCEPTED,
    )
# =========================
# Confirm Buyer Email
# =========================

class BuyerEmailConfirmationSerializer(serializers.Serializer):
    token = serializers.CharField(
        max_length=4096,
        trim_whitespace=True,
    )


class BuyerEmailConfirmationThrottle(SimpleRateThrottle):
    scope = "buyer-email-verification"
    rate = "20/hour"

    def get_cache_key(self, request, view):
        return self.cache_format % {
            "scope": self.scope,
            "ident": self.get_ident(request),
        }


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([BuyerEmailConfirmationThrottle])
def confirm_buyer_email(request):
    if not getattr(
        settings,
        "BUYER_REGISTRATION_ENABLED",
        False,
    ):
        return Response(
            {
                "error": (
                    "Buyer email verification is "
                    "not available yet."
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    serializer = BuyerEmailConfirmationSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    token = serializer.validated_data["token"]

    try:
        token_data = read_buyer_email_token(
            token
        )

    except BuyerEmailVerificationError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():
            registration = (
                BuyerRegistration.objects
                .select_for_update()
                .select_related("user")
                .get(
                    user_id=token_data["user_id"],
                    user__email__iexact=token_data["email"],
                )
            )

            # A phone number must be verified
            # before the buyer can activate
            # their account.
            if not registration.phone_verified_at:
                return Response(
                    {
                        "error": (
                            "Phone verification must "
                            "be completed first."
                        )
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Handle links that have already
            # been used successfully.
            if (
                registration.email_verified_at
                and registration.user.is_active
            ):
                return Response(
                    {
                        "message": (
                            "Your email is already verified."
                        ),
                        "account_activated": True,
                        "registration_intent": (
                            registration.registration_intent
                        ),
                    },
                    status=status.HTTP_200_OK,
                )

            now = timezone.now()

            if not registration.email_verified_at:
                registration.email_verified_at = now

                registration.save(
                    update_fields=[
                        "email_verified_at",
                        "updated_at",
                    ]
                )

            # Activate the Django account.
            if not registration.user.is_active:
                registration.user.is_active = True

                registration.user.save(
                    update_fields=[
                        "is_active",
                    ]
                )

            return Response(
                {
                    "message": (
                        "Your Yetesikaso account "
                        "has been activated successfully."
                    ),
                    "account_activated": True,
                    "registration_intent": (
                        registration.registration_intent
                    ),
                },
                status=status.HTTP_200_OK,
            )

    except BuyerRegistration.DoesNotExist:
        return Response(
            {
                "error": (
                    "This email verification link "
                    "is invalid or no longer available."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )