from app.contracts.registries import PlanRegistryContract
from app.registries.billing.local_price_books import (
    LOCAL_ADDITIONAL_LOCATION_PRICE_BOOK,
    LOCAL_MONTHLY_PRICE_BOOK,
    LOCAL_SETUP_FEE_BOOK,
    VOICE_OVERAGE_MINOR,
)
from app.registries.billing.plan_catalog import PLAN_DEFINITIONS
from app.schemas.constants.billing import PlanKey, SetupOption
from app.schemas.dto.billing import Money, PlanDefinition
from app.schemas.exceptions.application_errors import NotFoundError
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode


class PlanRegistry(PlanRegistryContract):
    """
    The concept's three plans with packages, priced in EUR, and the price
    books of explicit local prices (GEL, USD, AMD, ILS, KZT, PLN).

    A plan's own currency counts as a price-book currency, so EUR lookups
    return the EUR price. Other currencies return None unless the price book
    has them: prices are never converted here. A plan handed out is a copy;
    the price lookups read the stored plan, since a price is an immutable
    value (the country list asks hundreds of them per request).
    """

    def __init__(self) -> None:
        self._plans_by_key: dict[PlanKey, PlanDefinition] = {
            plan.key: plan for plan in PLAN_DEFINITIONS
        }

    def get(self, plan_key: PlanKey) -> PlanDefinition:
        return self._stored_plan(plan_key).model_copy(deep=True)

    def _stored_plan(self, plan_key: PlanKey) -> PlanDefinition:
        plan: PlanDefinition | None = self._plans_by_key.get(plan_key)
        if plan is None:
            raise NotFoundError(f"Plan {plan_key} is not offered.")

        return plan

    def list_all(self) -> list[PlanDefinition]:
        return [
            self._plans_by_key[plan_key].model_copy(deep=True)
            for plan_key in PlanKey
            if plan_key in self._plans_by_key
        ]

    def find_local_monthly_price(
        self,
        plan_key: PlanKey,
        currency_code: CurrencyCode,
    ) -> Money | None:
        return find_price_book_price(
            self._stored_plan(plan_key).monthly_price,
            LOCAL_MONTHLY_PRICE_BOOK.get(plan_key, ()),
            currency_code,
        )

    def find_local_overage_price(
        self, plan_key: PlanKey, currency_code: CurrencyCode
    ) -> Money | None:
        self._stored_plan(plan_key)
        amount = VOICE_OVERAGE_MINOR.get(currency_code)
        return (
            None
            if amount is None
            else Money(amount_minor=amount, currency_code=currency_code)
        )

    def find_local_setup_fee(
        self,
        plan_key: PlanKey,
        currency_code: CurrencyCode,
    ) -> Money | None:
        return find_price_book_price(
            self._stored_plan(plan_key).setup_fee,
            LOCAL_SETUP_FEE_BOOK.get(plan_key, ()),
            currency_code,
        )

    def find_local_additional_location_price(
        self,
        plan_key: PlanKey,
        currency_code: CurrencyCode,
    ) -> Money | None:
        return find_price_book_price(
            self._stored_plan(plan_key).additional_location_monthly_price,
            LOCAL_ADDITIONAL_LOCATION_PRICE_BOOK.get(plan_key, ()),
            currency_code,
        )

    def find_setup_fee(
        self,
        plan_key: PlanKey,
        option: SetupOption,
        currency_code: CurrencyCode,
    ) -> Money | None:
        if option is SetupOption.DONE_FOR_YOU:
            return self.find_local_setup_fee(plan_key, currency_code)

        for setup_fee in self.get(plan_key).setup_fees:
            if setup_fee.option is option and setup_fee.fee.amount_minor == 0:
                return Money(
                    amount_minor=MoneyAmountMinor(0), currency_code=currency_code
                )

        return None


def find_price_book_price(
    base_price: Money,
    local_prices: tuple[Money, ...],
    currency_code: CurrencyCode,
) -> Money | None:
    if base_price.currency_code == currency_code:
        return base_price

    for local_price in local_prices:
        if local_price.currency_code == currency_code:
            return local_price

    return None
