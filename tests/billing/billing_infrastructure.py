"""The billing testbed's base: clock, Flitt sandbox, registries and repositories."""

import httpx

from app.adapters.locks.in_memory_advisory_lock_adapter import (
    InMemoryAdvisoryLockAdapter,
)
from app.adapters.payments.flitt_payment_gateway_adapter import (
    FlittPaymentGatewayAdapter,
)
from app.adapters.payments.payment_gateway_router_adapter import (
    PaymentGatewayRouterAdapter,
)
from app.adapters.payments.stripe_billing_adapter import StripeBillingAdapter
from app.adapters.security.secret_cipher_adapter import SecretCipherAdapter
from app.adapters.storage.in_memory_document_collection import (
    InMemoryDocumentCollectionAdapter,
)
from app.clients.flitt.flitt_client import FlittClient
from app.clients.stripe.stripe_client import StripeClient
from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.contracts.registries import PlanRegistryContract
from app.registries.billing.plan_registry import PlanRegistry
from app.registries.locks.billing_credit_lock_registry import (
    BillingCreditLockRegistry,
)
from app.registries.locks.plan_change_lock_registry import PlanChangeLockRegistry
from app.repositories.activation_repositories import OnboardingRequestRepository
from app.repositories.assistant_repositories import (
    AssistantVersionRepository,
    AutotestRunRepository,
)
from app.repositories.billing_repositories import (
    InvoiceRepository,
    SubscriptionRepository,
    UsageEventRepository,
)
from app.repositories.booking_repositories import (
    HandoffRepository,
    UnansweredQuestionRepository,
)
from app.repositories.business_closure_repositories import (
    BusinessClosureRepository,
)
from app.repositories.business_repositories import BusinessRepository
from app.repositories.client_care_repositories import BillingCreditRepository
from app.repositories.conversation_repositories import MessageRepository
from app.repositories.payment_repositories import (
    PackageUsageWarningRepository,
    PaymentOrderRepository,
)
from app.repositories.payment_retry_repository import PaymentRetryRepository
from app.repositories.phone_number_repositories import PhoneNumberRepository
from app.repositories.subscription_event_repositories import (
    SubscriptionEventRepository,
)
from app.repositories.user_repositories import UserRepository
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.domain.assistants import AssistantVersionDocument, AutotestRunDocument
from app.schemas.domain.billing import (
    InvoiceDocument,
    OnboardingRequestDocument,
    SubscriptionDocument,
    UsageEventDocument,
)
from app.schemas.domain.billing_credits import BillingCreditDocument
from app.schemas.domain.business_closures import BusinessClosureDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.compliance import AuditLogEntryDocument
from app.schemas.domain.conversations import MessageDocument
from app.schemas.domain.handoffs import HandoffDocument, UnansweredQuestionDocument
from app.schemas.domain.package_usage import PackageUsageWarningDocument
from app.schemas.domain.payment_retries import PaymentRetryAttemptDocument
from app.schemas.domain.payments import PaymentOrderDocument
from app.schemas.domain.phone_numbers import PhoneNumberDocument
from app.schemas.domain.subscription_events import SubscriptionEventDocument
from app.schemas.domain.users import UserDocument
from app.schemas.typings.channels.constrained_strings import PublicBaseUrl
from app.schemas.typings.platform.constrained_strings import CabinetBaseUrl
from app.schemas.typings.platform.strings import PlatformIdentifier, PlatformSecret
from app.transformers.billing.billing_notice_transformer import BillingNoticeTransformer
from app.transformers.billing.invoice_description_transformer import (
    InvoiceDescriptionTransformer,
)
from app.transformers.invoicing.invoice_line_texts_transformer import (
    InvoiceLineTextsTransformer,
)
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from tests.billing.billing_fakes import AdjustableClock, RecordingNotifier
from tests.billing.billing_settings import (
    APP_BASE_URL,
    CABINET_ORIGIN,
    FLITT_MERCHANT_ID,
    FLITT_SECRET_KEY,
    STRIPE_SECRET_KEY,
    STRIPE_WEBHOOK_SECRET,
    build_settings,
)
from tests.billing.exchange_rate_fixtures import rate_registry
from tests.billing.flitt_sandbox import FlittSandbox
from tests.billing.invoicing_parts import InvoicingParts, build_invoicing_parts
from tests.billing.stripe_sandbox import StripeSandbox
from tests.compliance.audit_repositories import audit_log_repository
from tests.foundation.brand_repositories import in_memory_brand_repo
from tests.referrals.referral_parts import ReferralRepositories


class BillingInfrastructure:
    """In-memory repositories, the Flitt gateway over the sandbox and transformers."""

    def __init__(
        self,
        plan_registry: PlanRegistryContract | None = None,
        exchange_rate_registry: ExchangeRateRegistryContract | None = None,
        settings: AppSettings | None = None,
    ) -> None:
        self.clock = AdjustableClock()
        self.phone_number_repo = PhoneNumberRepository(
            InMemoryDocumentCollectionAdapter(PhoneNumberDocument)
        )
        self.notifier = RecordingNotifier()
        self.flitt = FlittSandbox()
        self.settings: AppSettings = settings or build_settings()
        self.invoicing: InvoicingParts = build_invoicing_parts(
            self.settings.seller, self.clock.wall_clock
        )
        self.plan_registry: PlanRegistryContract = plan_registry or PlanRegistry()
        self.exchange_rate_registry: ExchangeRateRegistryContract = (
            exchange_rate_registry or rate_registry()
        )
        resolver = LocalizedTextResolver()
        self.user_repo = UserRepository(
            InMemoryDocumentCollectionAdapter[UserDocument](UserDocument)
        )
        self.business_repo = BusinessRepository(
            InMemoryDocumentCollectionAdapter[BusinessDocument](BusinessDocument)
        )
        self.brand_repo = in_memory_brand_repo()
        self.subscription_repo = SubscriptionRepository(
            InMemoryDocumentCollectionAdapter[SubscriptionDocument](
                SubscriptionDocument
            )
        )
        self.invoice_repo = InvoiceRepository(
            InMemoryDocumentCollectionAdapter[InvoiceDocument](InvoiceDocument)
        )
        self.onboarding_request_repo = OnboardingRequestRepository(
            InMemoryDocumentCollectionAdapter[OnboardingRequestDocument](
                OnboardingRequestDocument
            )
        )
        self.usage_event_repo = UsageEventRepository(
            InMemoryDocumentCollectionAdapter[UsageEventDocument](UsageEventDocument)
        )
        self.payment_order_repo = PaymentOrderRepository(
            InMemoryDocumentCollectionAdapter[PaymentOrderDocument](
                PaymentOrderDocument
            )
        )
        self.warning_repo = PackageUsageWarningRepository(
            InMemoryDocumentCollectionAdapter[PackageUsageWarningDocument](
                PackageUsageWarningDocument
            )
        )
        self.billing_credit_repo = BillingCreditRepository(
            InMemoryDocumentCollectionAdapter[BillingCreditDocument](
                BillingCreditDocument
            )
        )
        self.credit_lock = BillingCreditLockRegistry(InMemoryAdvisoryLockAdapter())
        self.plan_change_lock = PlanChangeLockRegistry(InMemoryAdvisoryLockAdapter())
        self.subscription_event_repo = SubscriptionEventRepository(
            InMemoryDocumentCollectionAdapter[SubscriptionEventDocument](
                SubscriptionEventDocument
            )
        )
        self.business_closure_repo = BusinessClosureRepository(
            InMemoryDocumentCollectionAdapter[BusinessClosureDocument](
                BusinessClosureDocument
            )
        )
        self.audit_log_repo = audit_log_repository(
            InMemoryDocumentCollectionAdapter[AuditLogEntryDocument](
                AuditLogEntryDocument
            )
        )
        self.message_repo = MessageRepository(
            InMemoryDocumentCollectionAdapter[MessageDocument](MessageDocument)
        )
        self.handoff_repo = HandoffRepository(
            InMemoryDocumentCollectionAdapter[HandoffDocument](HandoffDocument)
        )
        self.question_repo = UnansweredQuestionRepository(
            InMemoryDocumentCollectionAdapter[UnansweredQuestionDocument](
                UnansweredQuestionDocument
            )
        )
        self.assistant_version_repo = AssistantVersionRepository(
            InMemoryDocumentCollectionAdapter[AssistantVersionDocument](
                AssistantVersionDocument
            )
        )
        self.autotest_run_repo = AutotestRunRepository(
            InMemoryDocumentCollectionAdapter[AutotestRunDocument](AutotestRunDocument)
        )
        self.flitt_client = FlittClient(
            merchant_id=PlatformIdentifier(FLITT_MERCHANT_ID),
            secret_key=PlatformSecret(FLITT_SECRET_KEY),
            transport=httpx.MockTransport(self.flitt.handle),
        )
        self.stripe = StripeSandbox()
        self.stripe_client = StripeClient(
            secret_key=PlatformSecret(STRIPE_SECRET_KEY),
            webhook_secret=PlatformSecret(STRIPE_WEBHOOK_SECRET),
            transport=httpx.MockTransport(self.stripe.handle),
        )
        self.payment_gateway = PaymentGatewayRouterAdapter(
            flitt_gateway=FlittPaymentGatewayAdapter(
                flitt_client=self.flitt_client,
                app_base_url=PublicBaseUrl(APP_BASE_URL),
                wall_clock=self.clock.wall_clock,
            ),
            stripe_gateway=StripeBillingAdapter(
                stripe_client=self.stripe_client,
                cabinet_base_url=CabinetBaseUrl(CABINET_ORIGIN),
                wall_clock=self.clock.wall_clock,
            ),
        )
        self.secret_cipher = SecretCipherAdapter(self.settings)
        self.payment_retry_repo = PaymentRetryRepository(
            InMemoryDocumentCollectionAdapter[PaymentRetryAttemptDocument](
                PaymentRetryAttemptDocument
            )
        )
        self.invoice_description_transformer = InvoiceDescriptionTransformer(resolver)
        self.invoice_line_texts_transformer = InvoiceLineTextsTransformer(resolver)
        self.notice_transformer = BillingNoticeTransformer(resolver)
        self.referrals = ReferralRepositories()
        self.referral_earnings = self.referrals.earnings(
            billing_credit_repo=self.billing_credit_repo,
            subscription_repo=self.subscription_repo,
            business_repo=self.business_repo,
            plan_registry=self.plan_registry,
            wall_clock=self.clock.wall_clock,
        )
