from app.contracts.invoicing import InvoiceIssuingFacilitatorContract
from app.contracts.repositories.billing_repositories import InvoiceRepoContract
from app.contracts.repositories.business_closure_repositories import (
    BusinessClosureRepoContract,
)
from app.contracts.repositories.subscription_event_repositories import (
    SubscriptionEventRepoContract,
)
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.dto.payment_webhooks import CheckoutScheduleQuery
from app.schemas.typings.billing.booleans import IsCheckoutScheduleCurrent
from app.use_cases.billing.payment_webhook.payment_page_fit import (
    is_checkout_schedule_current,
)
from app.use_cases.shared.billing_records import list_subscription_invoices
from app.use_cases.shared.subscription_pricing import subscription_price


class CheckCheckoutScheduleUseCase(
    UseCaseContract[CheckoutScheduleQuery, IsCheckoutScheduleCurrent]
):
    """
    Whether the automatic charges a checkout's page started still fit its
    subscription when the page's first payment arrives
    (`is_checkout_schedule_current`), read against what can have changed
    since the page opened: the subscription's bills, its price with tax
    now, its lifecycle steps and a closure of the business.
    """

    def __init__(
        self,
        invoice_repo: InvoiceRepoContract,
        invoice_issuing: InvoiceIssuingFacilitatorContract,
        subscription_event_repo: SubscriptionEventRepoContract,
        closure_repo: BusinessClosureRepoContract,
    ) -> None:
        self._invoice_repo: InvoiceRepoContract = invoice_repo
        self._invoice_issuing: InvoiceIssuingFacilitatorContract = invoice_issuing
        self._subscription_event_repo: SubscriptionEventRepoContract = (
            subscription_event_repo
        )
        self._closure_repo: BusinessClosureRepoContract = closure_repo

    def run(self, input_data: CheckoutScheduleQuery) -> IsCheckoutScheduleCurrent:
        subscription = input_data.subscription
        business = input_data.business
        return is_checkout_schedule_current(
            input_data.payment_order,
            subscription,
            list_subscription_invoices(self._invoice_repo, subscription),
            self._invoice_issuing.price_with_tax(
                business, subscription_price(subscription)
            ).total,
            self._subscription_event_repo.list_by_business(business.id),
            self._closure_repo.get(business.id),
        )
