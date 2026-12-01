from django import forms
from django.contrib import admin, messages
from django.db import transaction
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone



from .models import (
    DeliveryArrangement,
    DeliveryMoMoReceipt,
    GhanaCardVerification,
    Listing,
    ListingReport,
    Order,
    OrderItem,
    SellerEnquiry,
    SellerProfile,
)


from .services.ghana_card_encryption import decrypt_ghana_card_value

import httpx

from .api.views.delivery_payment_views import (
    verify_delivery_paystack,
)


class FafamesoListingAdminForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()

        if not cleaned_data.get("fafameso_plus_approved"):
            return cleaned_data

        requested = (
            cleaned_data["fafameso_plus_requested"]
            if "fafameso_plus_requested" in cleaned_data
            else self.instance.fafameso_plus_requested
        )

        if not requested:
            self.add_error(
                "fafameso_plus_approved",
                "A seller request is required before approval.",
            )

        if cleaned_data.get("status") != "published":
            self.add_error(
                "fafameso_plus_approved",
                "Only published listings can be approved.",
            )

        owner = cleaned_data.get("owner")

        if owner:
            profile = getattr(owner, "seller_profile", None)

            if (
                profile is None
                or profile.role != "seller"
                or profile.verification_status != "verified"
            ):
                self.add_error(
                    "fafameso_plus_approved",
                    "The seller must be verified before approval.",
                )

        return cleaned_data

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    form = FafamesoListingAdminForm

    def get_readonly_fields(self, request, obj=None):
        readonly = super().get_readonly_fields(request, obj)

        # Seller requests cannot be changed in Django Admin.
        readonly = (*readonly, "fafameso_plus_requested")

        # Only superusers can approve Fafameso Plus.
        if not request.user.is_superuser:
            readonly = (*readonly, "fafameso_plus_approved")

        return readonly

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            previously_approved = False

            if change:
                previously_approved = (
                    Listing.objects.filter(pk=obj.pk)
                    .values_list(
                        "fafameso_plus_approved",
                        flat=True,
                    )
                    .first()
                ) or False

            if obj.fafameso_plus_approved != previously_approved:
                raise PermissionDenied(
                    "Only superusers can change Fafameso Plus approval."
                )

        super().save_model(request, obj, form, change)

    list_display = (
        "title",
        "price",
        "category",
        "location",
        "owner",
        "fafameso_plus_requested",
        "fafameso_plus_approved",
        "created_at",
    )

    search_fields = (
        "title",
        "description",
        "owner__username",
    )

    list_filter = (
        "category",
        "location",
        "fafameso_plus_requested",
        "fafameso_plus_approved",
    )


@admin.register(ListingReport)
class ListingReportAdmin(admin.ModelAdmin):
    list_display = (
        "listing",
        "user",
        "reason",
        "created_at",
    )

    search_fields = (
        "listing__title",
        "user__username",
        "user__email",
        "details",
    )

    list_filter = (
        "reason",
        "created_at",
    )

    readonly_fields = (
        "listing",
        "user",
        "reason",
        "details",
        "created_at",
    )

    ordering = (
        "-created_at",
    )


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "display_name",
        "user",
        "location",
        "verification_status",
        "onboarding_completed",
        "updated_at",
    )

    search_fields = (
        "display_name",
        "user__username",
        "user__email",
        "phone",
        "location",
    )

    list_filter = (
        "verification_status",
        "onboarding_completed",
        "location",
    )


@admin.register(GhanaCardVerification)
class GhanaCardVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "seller_profile",
        "status",
        "submitted_at",
        "reviewed_by",
        "reviewed_at",
    )

    list_filter = (
        "status",
        "submitted_at",
    )

    ordering = (
        "-submitted_at",
    )

    fields = (
        "seller_profile",
        "display_card_number",
        "display_card_name",
        "status",
        "rejection_reason",
        "submitted_at",
        "reviewed_by",
        "reviewed_at",
    )

    readonly_fields = (
        "seller_profile",
        "display_card_number",
        "display_card_name",
        "submitted_at",
        "reviewed_by",
        "reviewed_at",
    )

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Ghana Card number")
    def display_card_number(self, obj):
        return decrypt_ghana_card_value(obj.encrypted_card_number)

    @admin.display(description="Name on Ghana Card")
    def display_card_name(self, obj):
        return decrypt_ghana_card_value(obj.encrypted_card_name)

    def save_model(self, request, obj, form, change):
        if not request.user.is_active or not request.user.is_superuser:
            raise PermissionDenied

        if obj.status == "rejected" and not obj.rejection_reason.strip():
            raise ValidationError(
                "A rejection reason is required."
            )

        if obj.status == "pending":
            obj.reviewed_by = None
            obj.reviewed_at = None
        else:
            obj.reviewed_by = request.user
            obj.reviewed_at = timezone.now()

        super().save_model(request, obj, form, change)

        latest_submission = (
            GhanaCardVerification.objects
            .filter(seller_profile=obj.seller_profile)
            .order_by("-submitted_at", "-pk")
            .first()
        )

        if latest_submission and latest_submission.pk == obj.pk:
            obj.seller_profile.verification_status = obj.status
            obj.seller_profile.save(
                update_fields=["verification_status", "updated_at"]
            )


@admin.register(SellerEnquiry)
class SellerEnquiryAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "inquiry_type",
        "status",
        "email_notified",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
        "message",
    )

    list_filter = (
        "status",
        "inquiry_type",
        "created_at",
    )

    readonly_fields = (
        "full_name",
        "email",
        "phone",
        "inquiry_type",
        "message",
        "notification_sent_at",
        "created_at",
        "updated_at",
    )

    fields = (
        "full_name",
        "email",
        "phone",
        "inquiry_type",
        "message",
        "status",
        "notification_sent_at",
        "created_at",
        "updated_at",
    )

    ordering = (
        "-created_at",
    )

    list_per_page = 50

    @admin.display(
        boolean=True,
        description="Email notified",
    )
    def email_notified(self, obj):
        return obj.notification_sent_at is not None

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class OrderItemInline(admin.TabularInline):
    model = OrderItem

    extra = 0
    can_delete = False

    fields = (
        "listing",
        "seller",
        "quantity",
        "unit_price",
        "total_amount",
        "fulfilment_status",
        "dispatched_at",
        "completed_at",
    )

    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_active
            and request.user.is_staff
            and request.user.has_perm("marketplace.view_order")
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_reference",
        "buyer",
        "total_amount",
        "payment_status",
        "fulfilment_status",
        "delivery_city",
        "delivery_region",
        "created_at",
    )

    search_fields = (
        "order_reference",
        "buyer__username",
        "buyer__email",
        "delivery_recipient_name",
        "delivery_phone",
        "delivery_city",
    )

    list_filter = (
        "payment_status",
        "fulfilment_status",
        "delivery_region",
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    list_per_page = 50

    fields = (
        "order_reference",
        "buyer",
        "total_amount",
        "payment_status",
        "fulfilment_status",
        "created_at",
        "paid_at",
        "completed_at",
        "cancelled_at",
        "expires_at",
        "delivery_recipient_name",
        "delivery_phone",
        "delivery_region",
        "delivery_city",
        "delivery_address",
        "delivery_instructions",
    )

    readonly_fields = fields

    inlines = (
        OrderItemInline,
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False



class DeliveryQuotationAdminForm(forms.ModelForm):
    customer_accepted = forms.BooleanField(
        required=False,
        label="Customer accepted the delivery quotation",
        help_text=(
            "Tick only after contacting the customer "
            "and confirming their agreement to the fee."
        ),
    )

    class Meta:
        model = DeliveryArrangement
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()

        delivery_fee = cleaned_data.get("delivery_fee")
        customer_accepted = cleaned_data.get("customer_accepted")
        payment_method = cleaned_data.get("payment_method")
        acceptance_notes = (
            cleaned_data.get("acceptance_notes") or ""
        ).strip()

        if delivery_fee is None or delivery_fee <= 0:
            self.add_error(
                "delivery_fee",
                "Enter a delivery fee greater than zero.",
            )

        if (
            self.instance.pk
            and self.instance.order.payment_status != "paid"
        ):
            raise ValidationError(
                "The product payment must be confirmed "
                "before a delivery quotation can be issued."
            )

        if customer_accepted:
            if (
                not self.instance.pk
                or self.instance.quotation_status != "quoted"
            ):
                raise ValidationError(
                    "Save the delivery quotation before "
                    "recording customer acceptance."
                )

            if delivery_fee != self.instance.delivery_fee:
                self.add_error(
                    "delivery_fee",
                    "Save the revised delivery quotation "
                    "before recording customer acceptance.",
                )

            if not payment_method:
                self.add_error(
                    "payment_method",
                    "Select the customer's delivery "
                    "payment method.",
                )

            if not acceptance_notes:
                self.add_error(
                    "acceptance_notes",
                    "Record how the customer confirmed "
                    "their acceptance.",
                )

        elif payment_method:
            self.add_error(
                "payment_method",
                "Select a payment method only when "
                "recording customer acceptance.",
            )

        return cleaned_data


@admin.register(DeliveryArrangement)
class DeliveryArrangementAdmin(admin.ModelAdmin):
    form = DeliveryQuotationAdminForm

    actions = (
        "authorise_dispatch",
        "mark_dispatched",
        "reschedule_dispatch",
        "mark_replacement_dispatched",
        "verify_paystack_delivery",
    )


    list_display = (
        "order_reference",
        "buyer",
        "product_payment_status",
        "delivery_fee",
        "quotation_status",
        "payment_method",
        "payment_status",
        "dispatch_status",
        "created_at",
    )

    search_fields = (
        "order__order_reference",
        "order__buyer__username",
        "order__buyer__email",
        "order__delivery_recipient_name",
        "order__delivery_phone",
    )

    list_filter = (
        "quotation_status",
        "payment_method",
        "payment_status",
        "dispatch_status",
        "created_at",
    )


    fields = (
        "order",
        "product_payment_status",
        "delivery_fee",
        "quotation_status",
        "quoted_at",
        "customer_accepted",
        "payment_method",
        "acceptance_notes",
        "accepted_at",
        "payment_status",
        "payment_confirmed_at",
        "dispatch_status",
        "reschedule_notes",
        "rescheduled_at",
        "created_at",
        "updated_at",
    )



    readonly_fields = (
        "order",
        "product_payment_status",
        "quotation_status",
        "quoted_at",
        "accepted_at",
        "payment_status",
        "payment_confirmed_at",
        "dispatch_status",
        "reschedule_notes",
        "rescheduled_at",
        "created_at",
        "updated_at",
    )


    ordering = ("-created_at",)

    list_per_page = 50

    list_select_related = (
        "order",
        "order__buyer",
    )

    @admin.display(description="Order Reference")
    def order_reference(self, obj):
        return obj.order.order_reference

    @admin.display(description="Buyer")
    def buyer(self, obj):
        return obj.order.buyer.username

    @admin.display(description="Product Payment")
    def product_payment_status(self, obj):
        return obj.order.payment_status

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        if not super().has_change_permission(request, obj):
            return False

        if not request.user.has_perm("marketplace.view_order"):
            return False

        if obj is not None:
            if obj.quotation_status == "accepted":
                return False

            if obj.payment_status == "paid":
                return False

            if obj.dispatch_status != "pending":
                return False

        return True


    def save_model(self, request, obj, form, change):
        if form.cleaned_data.get("customer_accepted"):
            obj.quotation_status = "accepted"
            obj.accepted_at = timezone.now()
            obj.acceptance_notes = (
                form.cleaned_data["acceptance_notes"].strip()
            )
        else:
            obj.quotation_status = "quoted"
            obj.quoted_at = timezone.now()

        super().save_model(request, obj, form, change)

    @admin.action(
        description="Authorise selected deliveries for dispatch",
    )
    def authorise_dispatch(self, request, queryset):
        if not self.has_change_permission(request):
            raise PermissionDenied(
                "You are not authorised to manage deliveries."
            )

        authorised = 0
        skipped = 0

        with transaction.atomic():
            arrangements = (
                DeliveryArrangement.objects
                .select_for_update()
                .select_related("order")
                .filter(
                    pk__in=queryset.values_list("pk", flat=True)
                )
            )

            for arrangement in arrangements:
                order = arrangement.order

                if (
                    order.payment_status != "paid"
                    or order.fulfilment_status != "paid"
                ):
                    skipped += 1
                    continue

                if arrangement.quotation_status != "accepted":
                    skipped += 1
                    continue

                if (
                    arrangement.delivery_fee is None
                    or arrangement.delivery_fee <= 0
                ):
                    skipped += 1
                    continue

                if arrangement.dispatch_status != "pending":
                    skipped += 1
                    continue

                if order.items.exclude(
                    fulfilment_status="paid"
                ).exists():
                    skipped += 1
                    continue

                if arrangement.payment_method == "paystack_link":
                    if (
                        arrangement.payment_status != "paid"
                        or arrangement.payment_confirmed_at is None
                    ):
                        skipped += 1
                        continue

                elif arrangement.payment_method == "momo_on_delivery":
                    pass

                else:
                    skipped += 1
                    continue

                arrangement.dispatch_status = "ready"
                arrangement.save(
                    update_fields=[
                        "dispatch_status",
                        "updated_at",
                    ]
                )

                authorised += 1

        if authorised:
            self.message_user(
                request,
                f"{authorised} delivery arrangement(s) "
                "authorised for dispatch.",
                level=messages.SUCCESS,
            )

        if skipped:
            self.message_user(
                request,
                f"{skipped} delivery arrangement(s) "
                "were not eligible for dispatch authorisation.",
                level=messages.WARNING,
            )

    @admin.action(
        description="Mark selected deliveries as dispatched",
    )
    def mark_dispatched(self, request, queryset):
        if not self.has_change_permission(request):
            raise PermissionDenied(
                "You are not authorised to manage deliveries."
            )

        dispatched = 0
        skipped = 0

        with transaction.atomic():
            arrangements = (
                DeliveryArrangement.objects
                .select_for_update()
                .select_related("order")
                .filter(
                    pk__in=queryset.values_list("pk", flat=True)
                )
                .order_by("pk")
            )

            for arrangement in arrangements:
                order = arrangement.order

                if (
                    order.payment_status != "paid"
                    or order.fulfilment_status != "paid"
                ):
                    skipped += 1
                    continue

                if (
                    arrangement.quotation_status != "accepted"
                    or arrangement.accepted_at is None
                ):
                    skipped += 1
                    continue

                if (
                    arrangement.delivery_fee is None
                    or arrangement.delivery_fee <= 0
                ):
                    skipped += 1
                    continue

                if arrangement.dispatch_status != "ready":
                    skipped += 1
                    continue

                if arrangement.payment_method == "paystack_link":
                    if (
                        arrangement.payment_status != "paid"
                        or arrangement.payment_confirmed_at is None
                    ):
                        skipped += 1
                        continue

                elif arrangement.payment_method != "momo_on_delivery":
                    skipped += 1
                    continue

                items = list(
                    OrderItem.objects
                    .select_for_update()
                    .filter(order=order)
                )

                if not items or any(
                    item.fulfilment_status != "paid"
                    for item in items
                ):
                    skipped += 1
                    continue

                now = timezone.now()

                OrderItem.objects.filter(
                    pk__in=[item.pk for item in items]
                ).update(
                    fulfilment_status="dispatched",
                    dispatched_at=now,
                )

                order.fulfilment_status = "dispatched"
                order.save(
                    update_fields=["fulfilment_status"]
                )

                arrangement.dispatch_status = "dispatched"
                arrangement.save(
                    update_fields=[
                        "dispatch_status",
                        "updated_at",
                    ]
                )

                dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"{dispatched} delivery arrangement(s) "
                "marked as dispatched.",
                level=messages.SUCCESS,
            )

        if skipped:
            self.message_user(
                request,
                f"{skipped} delivery arrangement(s) "
                "were not eligible for dispatch.",
                level=messages.WARNING,
            )

    @admin.action(
        description="Arrange replacement dispatch for selected deliveries",
    )
    def reschedule_dispatch(self, request, queryset):
        if not self.has_change_permission(request):
            raise PermissionDenied(
                "You are not authorised to manage deliveries."
            )

        rescheduled = 0
        skipped = 0

        with transaction.atomic():
            arrangements = (
                DeliveryArrangement.objects
                .select_for_update()
                .select_related("order")
                .filter(
                    pk__in=queryset.values_list("pk", flat=True)
                )
                .order_by("pk")
            )

            for arrangement in arrangements:
                order = arrangement.order

                if (
                    order.payment_status != "paid"
                    or order.fulfilment_status != "dispatched"
                    or arrangement.dispatch_status != "dispatched"
                ):
                    skipped += 1
                    continue

                item_statuses = list(
                    order.items.values_list(
                        "fulfilment_status",
                        flat=True,
                    )
                )

                if not item_statuses or any(
                    item_status != "dispatched"
                    for item_status in item_statuses
                ):
                    skipped += 1
                    continue

                arrangement.dispatch_status = "rescheduling"
                arrangement.rescheduled_at = timezone.now()
                arrangement.reschedule_notes = (
                    "Previous dispatch could not be completed. "
                    "Replacement rider required."
                )

                arrangement.save(
                    update_fields=[
                        "dispatch_status",
                        "rescheduled_at",
                        "reschedule_notes",
                        "updated_at",
                    ]
                )

                rescheduled += 1

        if rescheduled:
            self.message_user(
                request,
                f"{rescheduled} delivery arrangement(s) "
                "marked for replacement dispatch.",
                level=messages.SUCCESS,
            )

        if skipped:
            self.message_user(
                request,
                f"{skipped} delivery arrangement(s) "
                "could not be rescheduled.",
                level=messages.WARNING,
            )

    @admin.action(
        description="Mark replacement rider as dispatched",
    )
    def mark_replacement_dispatched(self, request, queryset):
        if not self.has_change_permission(request):
            raise PermissionDenied(
                "You are not authorised to manage deliveries."
            )

        dispatched = 0
        skipped = 0

        with transaction.atomic():
            arrangements = (
                DeliveryArrangement.objects
                .select_for_update()
                .select_related("order")
                .filter(
                    pk__in=queryset.values_list("pk", flat=True)
                )
                .order_by("pk")
            )

            for arrangement in arrangements:
                order = arrangement.order

                if (
                    order.payment_status != "paid"
                    or order.fulfilment_status != "dispatched"
                    or arrangement.dispatch_status != "rescheduling"
                ):
                    skipped += 1
                    continue

                if (
                    arrangement.quotation_status != "accepted"
                    or arrangement.accepted_at is None
                    or arrangement.delivery_fee is None
                    or arrangement.delivery_fee <= 0
                ):
                    skipped += 1
                    continue

                if arrangement.payment_method == "paystack_link":
                    if (
                        arrangement.payment_status != "paid"
                        or arrangement.payment_confirmed_at is None
                    ):
                        skipped += 1
                        continue

                elif arrangement.payment_method != "momo_on_delivery":
                    skipped += 1
                    continue

                item_statuses = list(
                    order.items.values_list(
                        "fulfilment_status",
                        flat=True,
                    )
                )

                if not item_statuses or any(
                    item_status != "dispatched"
                    for item_status in item_statuses
                ):
                    skipped += 1
                    continue

                arrangement.dispatch_status = "dispatched"
                arrangement.save(
                    update_fields=[
                        "dispatch_status",
                        "updated_at",
                    ]
                )

                dispatched += 1

        if dispatched:
            self.message_user(
                request,
                f"{dispatched} replacement delivery "
                "arrangement(s) marked as dispatched.",
                level=messages.SUCCESS,
            )

        if skipped:
            self.message_user(
                request,
                f"{skipped} delivery arrangement(s) "
                "were not eligible for replacement dispatch.",
                level=messages.WARNING,
            )

    @admin.action(
        description="Verify selected Paystack delivery payments",
    )
    def verify_paystack_delivery(self, request, queryset):
        if not request.user.is_superuser:
            raise PermissionDenied(
                "Only superusers can verify delivery payments."
            )

        verified_count = 0
        skipped_count = 0

        for arrangement in queryset:
            try:
                verified = verify_delivery_paystack(
                    arrangement.pk
                )
            except (
                httpx.HTTPError,
                ValueError,
                DeliveryArrangement.DoesNotExist,
            ):
                verified = False

            if verified:
                verified_count += 1
            else:
                skipped_count += 1

        if verified_count:
            self.message_user(
                request,
                f"{verified_count} delivery payment(s) verified.",
                level=messages.SUCCESS,
            )

        if skipped_count:
            self.message_user(
                request,
                f"{skipped_count} payment(s) could not be verified.",
                level=messages.WARNING,
            )


class DeliveryMoMoReceiptForm(forms.ModelForm):
    wallet_verified = forms.BooleanField(
        required=True,
        label="I verified this payment in Yetesikaso's MoMo account",
    )

    class Meta:
        model = DeliveryMoMoReceipt
        fields = (
            "arrangement",
            "transaction_reference",
            "confirmed_amount",
        )

    def clean(self):
        cleaned = super().clean()

        arrangement = cleaned.get("arrangement")
        amount = cleaned.get("confirmed_amount")

        if not arrangement:
            return cleaned

        if (
            arrangement.order.payment_status != "paid"
            or arrangement.quotation_status != "accepted"
            or arrangement.accepted_at is None
            or arrangement.payment_method != "momo_on_delivery"
            or arrangement.dispatch_status != "dispatched"
            or arrangement.payment_status == "paid"
        ):
            raise ValidationError(
                "This arrangement is not eligible for "
                "MoMo delivery payment confirmation."
            )

        if amount != arrangement.delivery_fee:
            self.add_error(
                "confirmed_amount",
                "The amount must match the agreed delivery fee.",
            )

        return cleaned


@admin.register(DeliveryMoMoReceipt)
class DeliveryMoMoReceiptAdmin(admin.ModelAdmin):
    form = DeliveryMoMoReceiptForm

    list_display = (
        "arrangement",
        "transaction_reference",
        "confirmed_amount",
        "verified_by",
        "verified_at",
    )

    search_fields = (
        "transaction_reference",
        "arrangement__order__order_reference",
    )

    fields = (
        "arrangement",
        "transaction_reference",
        "confirmed_amount",
        "wallet_verified",
        "verified_by",
        "verified_at",
    )

    readonly_fields = (
        "verified_by",
        "verified_at",
    )

    def has_add_permission(self, request):
        return (
            request.user.is_active
            and request.user.is_superuser
        )

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            raise PermissionDenied

        with transaction.atomic():
            arrangement = (
                DeliveryArrangement.objects
                .select_for_update()
                .select_related("order")
                .get(pk=obj.arrangement_id)
            )

            if (
                arrangement.order.payment_status != "paid"
                or arrangement.quotation_status != "accepted"
                or arrangement.accepted_at is None
                or arrangement.payment_method != "momo_on_delivery"
                or arrangement.dispatch_status != "dispatched"
                or arrangement.payment_status == "paid"
                or obj.confirmed_amount != arrangement.delivery_fee
            ):
                raise PermissionDenied(
                    "Delivery payment is not eligible for confirmation."
                )

            obj.verified_by = request.user

            super().save_model(
                request,
                obj,
                form,
                change,
            )

            arrangement.payment_status = "paid"
            arrangement.payment_confirmed_at = timezone.now()

            arrangement.save(
                update_fields=[
                    "payment_status",
                    "payment_confirmed_at",
                    "updated_at",
                ]
            )
