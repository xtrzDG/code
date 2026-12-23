from decimal import Decimal

from typed_time_provider import Microseconds, WallClock

from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.contracts.phone_numbers import PhoneNumberRepoContract
from app.contracts.registries import PlanRegistryContract
from app.contracts.repositories.billing_repositories import (
    InvoiceRepoContract,
    OnboardingRequestRepoContract,
    SubscriptionRepoContract,
    UsageEventRepoContract,
)
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.billing import (
    SetupOption,
    SubscriptionStatus,
)
from app.schemas.domain.billing import (
    InvoiceDocument,
    OnboardingRequestDocument,
    SubscriptionDocument,
)
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.billing import Money, PlanDefinition
from app.schemas.dto.billing_cabinet import (
    BillingOverview,
    BillingOverviewSource,
    PackageUsageView,
    SubscriptionView,
)
from app.schemas.dto.billing_ledger import PackageUsageTotals
from app.schemas.dto.custom_volume import VolumeChoice
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from app.use_cases.billing.billing_overview_invoices import overview_invoices
from app.use_cases.billing.number_rentals.next_rental_charge import next_rental_charge
from app.use_cases.shared.billing_records import (
    find_current_subscription,
    is_trial_available,
)
from app.use_cases.shared.custom_volume import volume_rules
from app.use_cases.shared.package_usage import (
    compute_usage_percent,
    summarize_package_usage,
)
from app.use_cases.shared.subscription_pricing import (
    current_overage_rate,
    quote_money,
    select_subscription_currency,
)
from app.use_cases.shared.trial_subscriptions import (
    choose_go_live_trial,
    is_trial_due_at_go_live,
)
from app.use_cases.shared.voice_charges import voice_charges
from app.utilities.billing.billing_periods import find_usage_window
from app.utilities.billing.voice_packages import (
    effective_plan,
    voice_package_history,
)
from app.utilities.billing.volume_plan import subscribed_plan
from app.utilities.localization.babel_locales import require_babel_locale
from app.utilities.money.money_math import multiply_money


class AssembleBillingOverviewUseCase(
    UseCaseContract[BillingOverviewSource, BillingOverview]
):
    """Billing, usage and monthly quotes for an authorized business."""

    def __init__(
        self,
        business_repo: BusinessRepoContract,
        subscription_repo: SubscriptionRepoContract,
        invoice_repo: InvoiceRepoContract,
        phone_number_repo: PhoneNumberRepoContract,
        usage_event_repo: UsageEventRepoContract,
        onboarding_request_repo: OnboardingRequestRepoContract,
        plan_registry: PlanRegistryContract,
        exchange_rate_registry: ExchangeRateRegistryContract,
        localized_text_resolver: LocalizedTextResolverContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._business_repo = business_repo
        self._subscription_repo: SubscriptionRepoContract = subscription_repo
        self._phone_number_repo = phone_number_repo
        self._invoice_repo: InvoiceRepoContract = invoice_repo
        self._usage_event_repo: UsageEventRepoContract = usage_event_repo
        self._onboarding_request_repo: OnboardingRequestRepoContract = (
            onboarding_request_repo
        )
        self._plan_registry: PlanRegistryContract = plan_registry
        self._exchange_rate_registry: ExchangeRateRegistryContract = (
            exchange_rate_registry
        )
        self._localized_text_resolver: LocalizedTextResolverContract = (
            localized_text_resolver
        )
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: BillingOverviewSource) -> BillingOverview:
        business: BusinessDocument = input_data.business
        language: LanguageTag = input_data.display_language or business.owner_language
        require_babel_locale(language)
        subscriptions: list[SubscriptionDocument] = (
            self._subscription_repo.list_by_business(business.id)
        )
        subscription: SubscriptionDocument | None = find_current_subscription(
            self._subscription_repo,
            business.id,
        )
        invoices: list[InvoiceDocument] = self._invoice_repo.list_by_business(
            business.id
        )
        currency_code: CurrencyCode = (
            subscription.currency_code
            if subscription is not None
            else select_subscription_currency(
                self._plan_registry,
                business.plan_key,
                business.currency_code,
            )
        )
        next_number_rental = next_rental_charge(
            business,
            self._phone_number_repo.find_held(business.id),
            subscription,
            invoices,
            self._exchange_rate_registry,
            language,
        )
        return BillingOverview(
            volume_rules=volume_rules(
                self._plan_registry, self._business_repo, business, currency_code
            ),
            business_id=business.id,
            display_language=language,
            currency_code=currency_code,
            service_mode=business.service_mode,
            is_trial_available=is_trial_available(subscriptions),
            does_trial_start_at_go_live=(
                business.published_assistant_version_id is None
                and is_trial_due_at_go_live(
                    subscriptions,
                    self._plan_registry.get(
                        choose_go_live_trial(business, subscription)[0]
                    ),
                )
            ),
            subscription=(
                None
                if subscription is None
                else self._view_subscription(subscription, language)
            ),
            usage=(
                None
                if subscription is None
                or subscription.status is SubscriptionStatus.INCOMPLETE
                else self._view_usage(business, subscription, language)
            ),
            next_number_rental=next_number_rental,
            invoices=overview_invoices(invoices, language),
        )

    def _view_subscription(
        self,
        subscription: SubscriptionDocument,
        language: LanguageTag,
    ) -> SubscriptionView:
        plan: PlanDefinition = subscribed_plan(self._plan_registry, subscription)
        return SubscriptionView(
            id=subscription.id,
            plan_key=subscription.plan_key,
            custom_volume=None
            if subscription.custom_volume is None
            else VolumeChoice(
                minutes=subscription.custom_volume.minutes,
                dialogs=subscription.custom_volume.dialogs,
                expected_price=plan.monthly_price,
                expected_overage_minor=subscription.custom_volume.overage_minor,
            ),
            plan_name=self._localized_text_resolver.resolve(plan.names, language),
            billing_period=subscription.billing_period,
            status=subscription.status,
            price=quote_money(
                Money(
                    amount_minor=subscription.price_minor,
                    currency_code=subscription.currency_code,
                ),
                False,
                language,
            ),
            trial_ends_at=subscription.trial_ends_at,
            period_start=subscription.period_start,
            period_end=subscription.period_end,
            grace_until=subscription.grace_until,
            has_auto_debit=subscription.provider_reference is not None,
            setup_option=subscription.setup_option,
            onboarding_requested_at=self._onboarding_requested_at(subscription),
            pause_starts_at=subscription.pause_starts_at,
            pause_until=subscription.pause_until,
        )

    def _onboarding_requested_at(
        self, subscription: SubscriptionDocument
    ) -> Microseconds | None:
        if subscription.setup_option is not SetupOption.DONE_FOR_YOU:
            return None

        request: OnboardingRequestDocument | None = (
            self._onboarding_request_repo.get_by_business(subscription.business_id)
        )
        return None if request is None else request.requested_at

    def _view_usage(
        self,
        business: BusinessDocument,
        subscription: SubscriptionDocument,
        language: LanguageTag,
    ) -> PackageUsageView:
        now = self._wall_clock.now_unix()
        plan = effective_plan(subscription, self._plan_registry, now)
        window_start, window_end = find_usage_window(
            subscription, now, business.timezone
        )
        events = self._usage_event_repo.list_by_business_between(
            business.id, window_start, window_end
        )
        totals: PackageUsageTotals = summarize_package_usage(
            events, window_start, window_end
        )
        overage_minutes, cost, estimated_cost = voice_charges(
            self._plan_registry,
            self._exchange_rate_registry,
            subscription.currency_code,
            events,
            voice_package_history(subscription, self._plan_registry),
            window_start,
            window_end,
            subscription.launch_pricing_at,
        )
        overage_price, is_estimated = current_overage_rate(
            subscription, self._plan_registry, self._exchange_rate_registry, now
        )
        return PackageUsageView(
            period_start=window_start,
            period_end=window_end,
            used_voice_minutes=totals.used_voice_minutes,
            included_voice_minutes=plan.included_voice_minutes,
            voice_usage_percent=compute_usage_percent(
                int(totals.used_voice_minutes),
                int(plan.included_voice_minutes),
            ),
            used_dialogs=totals.used_dialogs,
            included_dialogs=plan.included_dialogs,
            dialog_usage_percent=compute_usage_percent(
                int(totals.used_dialogs),
                int(plan.included_dialogs),
            ),
            overage_voice_minutes=overage_minutes,
            overage_price_per_minute=quote_money(overage_price, is_estimated, language),
            overage_cost=quote_money(
                cost if overage_minutes else multiply_money(overage_price, Decimal(0)),
                estimated_cost if overage_minutes else is_estimated,
                language,
            ),
        )
