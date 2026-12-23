"""The payment use cases of the billing testbed: checkout, webhooks, card on file."""

from dataclasses import dataclass

from typed_time_provider import Microseconds, WallClock

from app.adapters.locks.in_memory_advisory_lock_adapter import (
    InMemoryAdvisoryLockAdapter,
)
from app.adapters.rate_limits.in_memory_rate_limit_bucket_adapter import (
    InMemoryRateLimitBucketAdapter,
)
from app.contracts.use_case_contract import UseCaseContract
from app.facilitators.billing.dunning_notice_facilitator import (
    DunningNoticeFacilitator,
)
from app.facilitators.billing.payment_decline_watch_facilitator import (
    PaymentDeclineWatchFacilitator,
)
from app.registries.billing.payment_provider_registry import PaymentProviderRegistry
from app.registries.locks.payment_notification_lock_registry import (
    PaymentNotificationLockRegistry,
)
from app.schemas.configurations.payment_settings import PaymentSettings
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.typings.platform.strings import PlatformSecret
from app.use_cases.billing.card_on_file.get_payment_method_use_case import (
    GetPaymentMethodUseCase,
)
from app.use_cases.billing.card_on_file.retry_failed_payments_use_case import (
    RetryFailedPaymentsUseCase,
)
from app.use_cases.billing.card_on_file.start_card_setup_use_case import (
    StartCardSetupUseCase,
)
from app.use_cases.billing.issue_due_invoices_use_case import IssueDueInvoicesUseCase
from app.use_cases.billing.payment_webhook.apply_payment_event_use_case import (
    ApplyPaymentEventUseCase,
)
from app.use_cases.billing.payment_webhook.apply_payment_status_use_case import (
    ApplyPaymentStatusUseCase,
)
from app.use_cases.billing.payment_webhook.check_checkout_schedule_use_case import (
    CheckCheckoutScheduleUseCase,
)
from app.use_cases.billing.start_checkout_use_case import StartCheckoutUseCase
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from app.utilities.notifications.staff_link_signer import StaffLinkSigner
from tests.analytics.recording_product_events import RecordingProductEvents
from tests.billing.billing_infrastructure import BillingInfrastructure
from tests.billing.billing_settings import STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET
from tests.billing.synchronous_payment_webhook import SynchronousPaymentWebhook
from tests.foundation.access_support import ACCESS_SETTINGS
from tests.platform_ops.failure_signal_doubles import CountedSignals


@dataclass
class PaymentParts:
    provider_registry: PaymentProviderRegistry
    start_checkout: StartCheckoutUseCase
    apply_payment_status: ApplyPaymentStatusUseCase
    apply_event: ApplyPaymentEventUseCase
    process_webhook: SynchronousPaymentWebhook
    payment_declines: PaymentDeclineWatchFacilitator
    decline_signals: CountedSignals
    get_payment_method: GetPaymentMethodUseCase
    start_card_setup: StartCardSetupUseCase
    dunning_notices: DunningNoticeFacilitator
    retry_failed_payments: RetryFailedPaymentsUseCase


def build_payment_parts(
    world: BillingInfrastructure,
    authorize: UseCaseContract[BusinessAccessRequest, BusinessDocument],
    issue_due_invoices: IssueDueInvoicesUseCase,
    product_events: RecordingProductEvents,
) -> PaymentParts:
    """The payment use cases over the testbed (Stripe configured)."""

    wall_clock: WallClock[Microseconds] = world.clock.wall_clock
    registry = PaymentProviderRegistry(
        PaymentSettings(
            stripe_secret_key=PlatformSecret(STRIPE_SECRET_KEY),
            stripe_webhook_secret=PlatformSecret(STRIPE_WEBHOOK_SECRET),
        )
    )
    apply_payment_status = ApplyPaymentStatusUseCase(
        payment_gateway=world.payment_gateway,
        subscription_repo=world.subscription_repo,
        invoice_repo=world.invoice_repo,
        business_repo=world.business_repo,
        user_repo=world.user_repo,
        plan_registry=world.plan_registry,
        issue_due_invoices=issue_due_invoices,
        manager_notifier=world.notifier,
        billing_notice_transformer=world.notice_transformer,
        wall_clock=wall_clock,
        referral_earnings=world.referral_earnings,
        payment_retry_repo=world.payment_retry_repo,
        payment_order_repo=world.payment_order_repo,
        check_checkout_schedule=CheckCheckoutScheduleUseCase(
            invoice_repo=world.invoice_repo,
            invoice_issuing=world.invoicing.invoice_issuing,
            subscription_event_repo=world.subscription_event_repo,
            closure_repo=world.business_closure_repo,
        ),
    )
    decline_signals = CountedSignals()
    payment_declines = PaymentDeclineWatchFacilitator(
        buckets=InMemoryRateLimitBucketAdapter(),
        signal_counter=decline_signals,
        wall_clock=wall_clock,
    )
    apply_event = ApplyPaymentEventUseCase(
        payment_gateway=world.payment_gateway,
        notification_lock=PaymentNotificationLockRegistry(
            InMemoryAdvisoryLockAdapter()
        ),
        payment_order_repo=world.payment_order_repo,
        subscription_repo=world.subscription_repo,
        business_repo=world.business_repo,
        apply_payment_status=apply_payment_status,
        secret_cipher=world.secret_cipher,
        wall_clock=wall_clock,
        product_events=product_events,
        payment_declines=payment_declines,
        invoice_issuing=world.invoicing.invoice_issuing,
        invoice_repo=world.invoice_repo,
    )
    dunning_notices = DunningNoticeFacilitator(
        user_repo=world.user_repo,
        manager_notifier=world.notifier,
        link_signer=StaffLinkSigner(PlatformSecret("test-link-key-0000")),
        localized_text_resolver=LocalizedTextResolver(),
        app_settings=ACCESS_SETTINGS,
        wall_clock=wall_clock,
    )
    return PaymentParts(
        provider_registry=registry,
        start_checkout=StartCheckoutUseCase(
            authorize_business_access=authorize,
            subscription_repo=world.subscription_repo,
            invoice_repo=world.invoice_repo,
            payment_order_repo=world.payment_order_repo,
            issue_due_invoices=issue_due_invoices,
            payment_gateway=world.payment_gateway,
            app_settings=world.settings,
            wall_clock=wall_clock,
            invoice_issuing=world.invoicing.invoice_issuing,
            payment_provider_registry=registry,
            payment_declines=payment_declines,
        ),
        apply_payment_status=apply_payment_status,
        apply_event=apply_event,
        process_webhook=SynchronousPaymentWebhook(world.payment_gateway, apply_event),
        payment_declines=payment_declines,
        decline_signals=decline_signals,
        get_payment_method=GetPaymentMethodUseCase(
            authorize_business_access=authorize,
            subscription_repo=world.subscription_repo,
            invoice_repo=world.invoice_repo,
            payment_retry_repo=world.payment_retry_repo,
            plan_registry=world.plan_registry,
            payment_provider_registry=registry,
            wall_clock=wall_clock,
            invoice_issuing=world.invoicing.invoice_issuing,
            brand_repo=world.brand_repo,
            business_repo=world.business_repo,
        ),
        start_card_setup=StartCardSetupUseCase(
            authorize_business_access=authorize,
            subscription_repo=world.subscription_repo,
            invoice_repo=world.invoice_repo,
            payment_order_repo=world.payment_order_repo,
            payment_gateway=world.payment_gateway,
            payment_provider_registry=registry,
            invoice_issuing=world.invoicing.invoice_issuing,
            app_settings=world.settings,
            wall_clock=wall_clock,
            issue_due_invoices=issue_due_invoices,
            plan_registry=world.plan_registry,
            invoice_description_transformer=world.invoice_description_transformer,
            payment_declines=payment_declines,
        ),
        dunning_notices=dunning_notices,
        retry_failed_payments=RetryFailedPaymentsUseCase(
            business_repo=world.business_repo,
            subscription_repo=world.subscription_repo,
            invoice_repo=world.invoice_repo,
            payment_order_repo=world.payment_order_repo,
            payment_retry_repo=world.payment_retry_repo,
            plan_registry=world.plan_registry,
            payment_gateway=world.payment_gateway,
            secret_cipher=world.secret_cipher,
            dunning_notices=dunning_notices,
            wall_clock=wall_clock,
        ),
    )
