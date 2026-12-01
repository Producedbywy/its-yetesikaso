from django.urls import path

from .views import my_listings

from marketplace.api.views.listing_views import (
    listings,
    nearby_listings,
    geocode_manual_location,
    create_listing,
    listing_detail,
    mark_listing_sold,
    create_order_item_review,
)

from marketplace.api.views.auth_views import (
    register,
    password_reset_request,
    password_reset_confirm,
    get_profile,
    update_profile,
    upgrade_profile,
    public_seller_profile,
)

from marketplace.api.views.buyer_registration_views import (
    start_buyer_registration,
    verify_buyer_phone,
    resend_buyer_otp,
    send_buyer_email_confirmation,
    confirm_buyer_email,
)

from marketplace.api.views.message_views import (
    create_conversation,
    conversations,
    conversation_messages,
)

from marketplace.api.views.job_views import (
    jobs,
    job_detail,
    my_jobs,
    create_job,
    employer_job_detail,
)

from marketplace.api.views.application_views import (
    apply_to_job,
    my_applications,
    employer_applications,
    application_detail,
)

from marketplace.api.views.favourite_views import (
    my_favourites,
    favourite_listing,
)

from marketplace.api.views.report_views import (
    report_listing,
)

from marketplace.api.views.seller_enquiry_views import (
    submit_seller_enquiry,
)

from marketplace.api.views.block_views import (
    user_block,
)

from marketplace.api.views.cart_views import (
    my_cart,
    add_to_cart,
    update_cart_item,
    remove_from_cart,
    clear_cart,
    checkout_cart,
    buy_now,
)

from marketplace.api.views.payment_views import (
    initialize_payment,
    verify_payment,
)

from marketplace.api.views.webhook_views import (
    paystack_webhook,
)

from marketplace.api.views.fulfilment_views import (
    seller_order_items,
    dispatch_order_item,
    confirm_delivery,
)

from marketplace.api.views.order_views import (
    my_orders,
    order_detail,
)

urlpatterns = [

    # =========================
    # Listings
    # =========================

    path(
        "listings/",
        listings,
        name="listings",
    ),

    path(
        "locations/geocode/",
        geocode_manual_location,
        name="location-geocode",
    ),

    path(
        "listings/nearby/",
        nearby_listings,
        name="nearby-listings",
    ),

    path(
        "listings/create/",
        create_listing,
        name="create-listing",
    ),

    path(
        "listings/<int:listing_id>/",
        listing_detail,
        name="listing-detail",
    ),

    path(
        "listings/<int:listing_id>/sold/",
        mark_listing_sold,
        name="mark-listing-sold",
    ),

    path(
        "listings/<int:listing_id>/report/",
        report_listing,
        name="report-listing",
    ),

    path(
        "listings/me/",
        my_listings,
        name="my-listings",
    ),

    path(
        "orders/items/<int:order_item_id>/review/",
        create_order_item_review,
        name="create-order-item-review",
    ),

    # =========================
    # Favourites
    # =========================

    path(
        "favourites/",
        my_favourites,
        name="my-favourites",
    ),

    path(
        "listings/<int:listing_id>/favourite/",
        favourite_listing,
        name="favourite-listing",
    ),

    # =========================
    # Cart
    # =========================

    path(
        "cart/",
        my_cart,
        name="my-cart",
    ),

    path(
        "cart/add/",
        add_to_cart,
        name="add-to-cart",
    ),

    path(
        "cart/items/<int:cart_item_id>/",
        update_cart_item,
        name="update-cart-item",
    ),

    path(
        "cart/items/<int:cart_item_id>/remove/",
        remove_from_cart,
        name="remove-from-cart",
    ),

    path(
        "cart/clear/",
        clear_cart,
        name="clear-cart",
    ),

    path(
        "cart/checkout/",
        checkout_cart,
        name="checkout-cart",
    ),

    path(
        "buy-now/",
        buy_now,
        name="buy-now",
    ),

    path(
        "payments/initialize/",
        initialize_payment,
        name="initialize-payment",
    ),

    path(
        "payments/verify/",
        verify_payment,
        name="verify-payment",
    ),

    path(
        "payments/webhook/",
        paystack_webhook,
        name="paystack-webhook",
    ),

    # =========================
    # Orders
    # =========================

    path(
        "orders/",
        my_orders,
        name="my-orders",
    ),

    path(
        "orders/<str:order_reference>/",
        order_detail,
        name="order-detail",
    ),

    path(
        "seller/orders/",
        seller_order_items,
        name="seller-order-items",
    ),

    path(
        "seller/orders/<int:order_item_id>/dispatch/",
        dispatch_order_item,
        name="dispatch-order-item",
    ),

    path(
        "orders/items/<int:order_item_id>/confirm-delivery/",
        confirm_delivery,
        name="confirm-delivery",
    ),

    # =========================
    # Jobs
    # =========================

    path(
        "jobs/",
        jobs,
        name="jobs",
    ),

    path(
        "jobs/create/",
        create_job,
        name="create-job",
    ),

    path(
        "jobs/me/",
        my_jobs,
        name="my-jobs",
    ),

    path(
        "jobs/<int:job_id>/",
        job_detail,
        name="job-detail",
    ),

    path(
        "jobs/<int:job_id>/manage/",
        employer_job_detail,
        name="employer-job-detail",
    ),

    # =========================
    # Applications
    # =========================

    path(
        "jobs/<int:job_id>/apply/",
        apply_to_job,
        name="apply-to-job",
    ),

    path(
        "applications/me/",
        my_applications,
        name="my-applications",
    ),

    path(
        "applications/employer/",
        employer_applications,
        name="employer-applications",
    ),

    path(
        "applications/<int:application_id>/",
        application_detail,
        name="application-detail",
    ),

    # =========================
    # Auth
    # =========================

    path(
        "auth/register/",
        register,
        name="register",
    ),

    # =========================
    # Buyer Registration
    # =========================

    path(
        "auth/buyer-registration/start/",
        start_buyer_registration,
        name="buyer-registration-start",
    ),

    path(
        "auth/buyer-registration/verify-phone/",
        verify_buyer_phone,
        name="buyer-registration-verify-phone",
    ),

    path(
        "auth/buyer-registration/resend-code/",
        resend_buyer_otp,
        name="buyer-registration-resend-code",
    ),

    path(
        "auth/buyer-registration/send-email/",
        send_buyer_email_confirmation,
        name="buyer-registration-send-email",
    ),

    path(
        "auth/buyer-registration/confirm-email/",
        confirm_buyer_email,
        name="buyer-registration-confirm-email",
    ),

    path(
        "auth/password-reset/",
        password_reset_request,
        name="password-reset-request",
    ),

    path(
        "auth/password-reset/confirm/",
        password_reset_confirm,
        name="password-reset-confirm",
    ),

    # =========================
    # Seller Profile
    # =========================

    path(
        "auth/profile/",
        get_profile,
        name="get-profile",
    ),

    path(
        "auth/profile/update/",
        update_profile,
        name="update-profile",
    ),

    path(
        "auth/profile/upgrade/",
        upgrade_profile,
        name="upgrade-profile",
    ),

    path(
        "sellers/<str:username>/",
        public_seller_profile,
        name="public-seller-profile",
    ),

    path(
        "users/<int:user_id>/block/",
        user_block,
        name="user-block",
    ),

    # =========================
    # Messages
    # =========================

    path(
        "messages/conversations/",
        conversations,
        name="conversations",
    ),

    path(
        "messages/conversations/create/",
        create_conversation,
        name="create-conversation",
    ),

    path(
        "messages/conversations/<int:conversation_id>/messages/",
        conversation_messages,
        name="conversation-messages",
    ),

    # =========================
    # Seller Enquiries
    # =========================

    path(
        "seller-enquiries/",
        submit_seller_enquiry,
        name="submit-seller-enquiry",
    ),
]


from marketplace.api.views.delivery_payment_views import (
    start_delivery_payment,
    verify_delivery_payment,
)

urlpatterns += [
    path(
        "orders/<str:order_reference>/delivery-payment/start/",
        start_delivery_payment,
        name="start-delivery-payment",
    ),
    path(
        "orders/<str:order_reference>/delivery-payment/verify/",
        verify_delivery_payment,
        name="verify-delivery-payment",
    ),
]
