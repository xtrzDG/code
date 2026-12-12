from typed_time_provider import Microseconds, WallClock

from app.contracts.analytics import RecordProductEventFacilitatorContract
from app.contracts.billing import (
    PaymentGatewayAdapterContract,
    PaymentOrderRepoContract,
)
from app.contracts.plan_changes import PlanChangeLockRegistryContract
from app.contracts.registries import PlanRegistryContract
from app.contracts.repositories.billing_repositories import (
    InvoiceRepoContract,
    SubscriptionRepoContract,
)
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.analytics import ProductEventName
from app.schemas.constants.billing import (
    BillingPeriod,
    PlanKey,
    SubscriptionStatus,
)
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.dto.billing import Money
from app.schemas.dto.billing_cabinet import (
    BillingOverview,
    BillingOverviewSource,
    ChangePlanCommand,
)
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.use_cases.shared.billing_records import (
    require_current_subscription,
    void_superseded_invoices,
)
from app.use_cases.shared.brand_billing import is_additional_location
from app.use_cases.shared.custom_volume import resolve_volume
from app.use_cases.shared.recurring_charges import stop_recurring_charges
from app.use_cases.shared.subscription_pricing import price_subscription
from app.utilities.analytics.billing_event_drafts import billing_event
from app.utilities.billing.voice_packages import record_voice_package_change


class ChangePlanUseCase(UseCaseContract[ChangePlanCommand, BillingOverview]):
    """
    Owner switches plan or billing period (monthly or annual).

    The price stays in the subscription currency; annual is twelve months
    minus the annual discount, rounded in minor units; a further location
    of a brand pays the plan's additional-location price, so choosing the
    same plan again reprices a location that joined or left a brand since.
    The package changes
    at once; the new price applies from the next invoice. When the price or
    the charge interval changes, automatic charges at the old price are
    stopped at the provider and unpaid invoices at the old price are voided,
    so the owner pays the new price at the next checkout. Moving to annual
    voids an unpaid setup fee: an annual payment includes it. Moving to a
    plan without voice removes the voice agent at once. A paused
    subscription keeps its plan until it is resumed.
    """

    def __init__(
        self,
        authorize_business_access: UseCaseContract[
            BusinessAccessRequest,
            BusinessDocument,
        ],
        subscription_repo: SubscriptionRepoContract,
        invoice_repo: InvoiceRepoContract,
        business_repo: BusinessRepoContract,
        plan_registry: PlanRegistryContract,
        payment_gateway: PaymentGatewayAdapterContract,
        payment_order_repo: PaymentOrderRepoContract,
        assemble_billing_overview: UseCaseContract[
            BillingOverviewSource,
            BillingOverview,
        ],
        wall_clock: WallClock[Microseconds],
        remove_voice_agent: UseCaseContract[BusinessId, None],
        product_events: RecordProductEventFacilitatorContract,
        plan_change_lock: PlanChangeLockRegistryContract,
    ) -> None:
        self._plan_change_lock = plan_change_lock
        self._authorize_business_access: UseCaseContract[
            BusinessAccessRequest,
            BusinessDocument,
        ] = authorize_business_access
        self._subscription_repo: SubscriptionRepoContract = subscription_repo
        self._invoice_repo: InvoiceRepoContract = invoice_repo
        self._business_repo: BusinessRepoContract = business_repo
        self._plan_registry: PlanRegistryContract = plan_registry
        self._payment_gateway: PaymentGatewayAdapterContract = payment_gateway
        self._payment_order_repo: PaymentOrderRepoContract = payment_order_repo
        self._assemble_billing_overview: UseCaseContract[
            BillingOverviewSource,
            BillingOverview,
        ] = assemble_billing_overview
        self._wall_clock: WallClock[Microseconds] = wall_clock
        self._remove_voice_agent: UseCaseContract[BusinessId, None] = remove_voice_agent
        self._product_events: RecordProductEventFacilitatorContract = product_events

    def run(self, input_data: ChangePlanCommand) -> BillingOverview:
        business: BusinessDocument = self._authorize_business_access.run(
            BusinessAccessRequest(
                user_id=input_data.user_id,
                business_id=input_data.business_id,
                required_role=BusinessMemberRole.OWNER,
            )
        )
        with self._plan_change_lock.lock_for(business.id):
            return self._change(business, input_data)

    def _change(
        self, business: BusinessDocument, input_data: ChangePlanCommand
    ) -> BillingOverview:
        subscription: SubscriptionDocument = require_current_subscription(
            self._subscription_repo,
            business.id,
        )
        if subscription.status is SubscriptionStatus.PAUSED:
            raise ConflictError("Resume the paused subscription to change its plan.")

        request = input_data.request
        package = resolve_volume(
            self._plan_registry,
            self._business_repo,
            business,
            subscription.currency_code,
            request.plan_key,
            request.billing_period,
            request.custom_volume,
        )
        new_price: Money = (
            Money(
                amount_minor=package.monthly_minor,
                currency_code=subscription.currency_code,
            )
            if package
            else price_subscription(
                self._plan_registry,
                input_data.request.plan_key,
                input_data.request.billing_period,
                subscription.currency_code,
                is_additional_location(self._business_repo, business),
            )
        )
        is_charge_changed: bool = (
            new_price.amount_minor != subscription.price_minor
            or input_data.request.billing_period is not subscription.billing_period
        )
        if (
            not is_charge_changed
            and subscription.custom_volume == package
            and input_data.request.plan_key is subscription.plan_key
        ):
            return self._overview(business, input_data)

        now: Microseconds = self._wall_clock.now_unix()
        if is_charge_changed:
            stop_recurring_charges(
                self._payment_gateway, self._payment_order_repo, subscription
            )

        void_superseded_invoices(
            self._invoice_repo,
            subscription,
            now,
            price_changed=is_charge_changed,
            setup_included=input_data.request.billing_period is BillingPeriod.ANNUAL,
        )
        previous_plan_key: PlanKey = subscription.plan_key
        record_voice_package_change(
            subscription,
            self._plan_registry.get(input_data.request.plan_key),
            self._plan_registry,
            now,
            package,
        )
        subscription.custom_volume = package
        subscription.plan_key = input_data.request.plan_key
        subscription.billing_period = input_data.request.billing_period
        subscription.price_minor = new_price.amount_minor
        subscription.updated_at = now
        self._subscription_repo.save(subscription)
        self._product_events.record(
            billing_event(
                ProductEventName.PLAN_CHANGED,
                subscription,
                input_data.user_id,
                previous_plan_key,
            )
        )

        def change_plan(current: BusinessDocument) -> None:
            # Changed on the business as stored now, so an edit saved
            # meanwhile is kept.
            current.plan_key = input_data.request.plan_key
            current.updated_at = now

        business = self._business_repo.update(business.id, change_plan)
        if not self._plan_registry.get(input_data.request.plan_key).is_voice_included:
            self._remove_voice_agent.run(business.id)

        return self._overview(business, input_data)

    def _overview(
        self,
        business: BusinessDocument,
        input_data: ChangePlanCommand,
    ) -> BillingOverview:
        return self._assemble_billing_overview.run(
            BillingOverviewSource(
                business=business,
                display_language=input_data.display_language,
            )
        )
