
import hashlib
import hmac
import json
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from marketplace.api.views.delivery_payment_views import (
    verify_delivery_paystack,
)
from marketplace.api.views.webhook_views import paystack_webhook
from marketplace.models import (
    DeliveryArrangement,
    Order,
    Payment,
)


@override_settings(PAYSTACK_SECRET_KEY="test-secret-key")
class FafamesoDeliveryPaymentTests(TestCase):
    def setUp(self):
        self.buyer = get_user_model().objects.create_user(
            username="fafameso_test_buyer",
            email="fafameso-test@example.com",
            password="test-only-password",
        )

        self.order = Order.objects.create(
            buyer=self.buyer,
            order_reference="TEST-FAFAMESO-001",
            total_amount=Decimal("200.00"),
            payment_status="paid",
            fulfilment_status="paid",
        )

        self.product_payment = Payment.objects.create(
            order=self.order,
            reference="TEST-PRODUCT-PAYMENT-001",
            amount=Decimal("200.00"),
            status="successful",
        )

        self.arrangement = DeliveryArrangement.objects.create(
            order=self.order,
            delivery_fee=Decimal("35.00"),
            quotation_status="accepted",
            accepted_at=timezone.now(),
            payment_method="paystack_link",
            paystack_delivery_reference="YTD-TEST-001",
        )

    def paystack_result(self, amount=3500, payment_status="success"):
        return {
            "status": True,
            "data": {
                "status": payment_status,
                "reference": "YTD-TEST-001",
                "currency": "GHS",
                "amount": amount,
                "metadata": {
                    "payment_type": "fafameso_delivery",
                    "delivery_arrangement_id": self.arrangement.pk,
                    "order_reference": self.order.order_reference,
                },
            },
        }

    def assert_product_unchanged(self):
        self.order.refresh_from_db()
        self.product_payment.refresh_from_db()

        self.assertEqual(
            self.order.payment_status,
            "paid",
        )
        self.assertEqual(
            self.order.fulfilment_status,
            "paid",
        )
        self.assertEqual(
            self.order.total_amount,
            Decimal("200.00"),
        )
        self.assertEqual(
            self.product_payment.amount,
            Decimal("200.00"),
        )
        self.assertEqual(
            self.product_payment.status,
            "successful",
        )

    @patch(
        "marketplace.api.views.delivery_payment_views.httpx.get"
    )
    def test_successful_delivery_payment(self, mock_get):
        mock_get.return_value.json.return_value = (
            self.paystack_result()
        )

        verified = verify_delivery_paystack(
            self.arrangement.pk
        )

        self.assertTrue(verified)

        self.arrangement.refresh_from_db()
        self.assertEqual(
            self.arrangement.payment_status,
            "paid",
        )
        self.assertIsNotNone(
            self.arrangement.payment_confirmed_at
        )

        self.assert_product_unchanged()

    @patch(
        "marketplace.api.views.delivery_payment_views.httpx.get"
    )
    def test_incorrect_amount_is_rejected(self, mock_get):
        mock_get.return_value.json.return_value = (
            self.paystack_result(amount=3400)
        )

        with self.assertRaises(ValueError):
            verify_delivery_paystack(
                self.arrangement.pk
            )

        self.arrangement.refresh_from_db()

        self.assertEqual(
            self.arrangement.payment_status,
            "unpaid",
        )
        self.assert_product_unchanged()

    @patch(
        "marketplace.api.views.delivery_payment_views.httpx.get"
    )
    def test_pending_payment_is_not_accepted(self, mock_get):
        mock_get.return_value.json.return_value = (
            self.paystack_result(
                payment_status="pending"
            )
        )

        verified = verify_delivery_paystack(
            self.arrangement.pk
        )

        self.assertFalse(verified)

        self.arrangement.refresh_from_db()
        self.assertEqual(
            self.arrangement.payment_status,
            "unpaid",
        )

    @patch(
        "marketplace.api.views.delivery_payment_views.httpx.get"
    )
    def test_duplicate_verification_is_safe(self, mock_get):
        mock_get.return_value.json.return_value = (
            self.paystack_result()
        )

        self.assertTrue(
            verify_delivery_paystack(self.arrangement.pk)
        )

        self.assertTrue(
            verify_delivery_paystack(self.arrangement.pk)
        )

        mock_get.assert_called_once()
        self.assert_product_unchanged()

    @patch(
        "marketplace.api.views.delivery_payment_views.httpx.get"
    )
    def test_signed_delivery_webhook(self, mock_get):
        mock_get.return_value.json.return_value = (
            self.paystack_result()
        )

        payload = {
            "event": "charge.success",
            "data": {
                "status": "success",
                "reference": "YTD-TEST-001",
            },
        }

        body = json.dumps(payload).encode("utf-8")

        signature = hmac.new(
            b"test-secret-key",
            body,
            hashlib.sha512,
        ).hexdigest()

        request = APIRequestFactory().post(
            "/api/payments/webhook/",
            data=body,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE=signature,
        )

        response = paystack_webhook(request)

        self.assertEqual(response.status_code, 200)

        self.arrangement.refresh_from_db()
        self.assertEqual(
            self.arrangement.payment_status,
            "paid",
        )
        self.assert_product_unchanged()

    def test_invalid_webhook_signature_is_rejected(self):
        payload = {
            "event": "charge.success",
            "data": {
                "status": "success",
                "reference": "YTD-TEST-001",
            },
        }

        request = APIRequestFactory().post(
            "/api/payments/webhook/",
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE="invalid",
        )

        response = paystack_webhook(request)

        self.assertEqual(response.status_code, 401)

        self.arrangement.refresh_from_db()
        self.assertEqual(
            self.arrangement.payment_status,
            "unpaid",
        )


class SellerTermsAcceptanceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="seller_terms_test_user",
            email="seller-terms-test@example.com",
            password="test-only-password",
        )

    def application_data(self):
        return {
            "role": "seller",
            "display_name": "Test Seller",
            "phone": "0200000000",
            "location": "Accra",
            "bio": "Test seller application",
            "ghana_card_name": "Test Applicant",
            "ghana_card_number": "TEST-CARD-NUMBER",
            "seller_type": "individual",
        }

    def submit_application(self, data):
        from rest_framework.test import force_authenticate
        from marketplace.api.views.auth_views import upgrade_profile

        request = APIRequestFactory().post(
            "/api/auth/profile/upgrade/",
            data,
            format="json",
        )
        force_authenticate(request, user=self.user)

        with patch(
            "marketplace.api.views.auth_views.encrypt_ghana_card_value",
            return_value="test-encrypted-value",
        ):
            return upgrade_profile(request)

    def test_seller_without_acceptance_is_rejected(self):
        response = self.submit_application(
            self.application_data()
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            "seller_terms_accepted",
            response.data["errors"],
        )

        profile = self.user.seller_profile
        self.assertEqual(profile.role, "user")
        self.assertIsNone(profile.seller_terms_accepted_at)

    def test_seller_acceptance_is_recorded(self):
        data = self.application_data()
        data["seller_terms_accepted"] = True

        response = self.submit_application(data)

        self.assertEqual(response.status_code, 200)

        profile = self.user.seller_profile
        self.assertEqual(profile.role, "seller")
        self.assertEqual(profile.seller_type, "individual")
        self.assertEqual(
            profile.verification_status,
            "pending",
        )
        self.assertIsNotNone(
            profile.seller_terms_accepted_at
        )
        self.assertEqual(
            profile.seller_terms_version,
            "2026-12-01",
        )

    def test_employer_does_not_require_seller_terms(self):
        data = self.application_data()
        data["role"] = "employer"
        data.pop("seller_type")

        response = self.submit_application(data)

        self.assertEqual(response.status_code, 200)

        profile = self.user.seller_profile
        self.assertEqual(profile.role, "employer")
        self.assertEqual(
            profile.verification_status,
            "pending",
        )
        self.assertIsNone(
            profile.seller_terms_accepted_at
        )
        self.assertEqual(
            profile.seller_terms_version,
            "",
        )
