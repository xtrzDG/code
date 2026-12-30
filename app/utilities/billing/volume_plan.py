"""Attach the agreed allowances and label to the underlying channel entitlements."""

from app.contracts.registries import PlanRegistryContract
from app.schemas.domain.billing import SubscriptionDocument, VolumePackage
from app.schemas.dto.billing import Money, PlanDefinition
from app.schemas.dto.localization import LocalizedText
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.localization.owner_texts import owner_text

CUSTOM_VOLUME_NAME: LocalizedText = owner_text("plans.custom.name")


def package_plan(
    plan: PlanDefinition, package: VolumePackage | None, currency: CurrencyCode
) -> PlanDefinition:
    if package is None:
        return plan
    return plan.model_copy(
        update={
            "names": CUSTOM_VOLUME_NAME,
            "included_voice_minutes": package.minutes,
            "included_dialogs": package.dialogs,
            "monthly_price": Money(
                amount_minor=package.monthly_minor, currency_code=currency
            ),
            "overage_price_per_minute": Money(
                amount_minor=package.overage_minor, currency_code=currency
            ),
        }
    )


def subscribed_plan(
    plans: PlanRegistryContract, subscription: SubscriptionDocument
) -> PlanDefinition:
    return package_plan(
        plans.get(subscription.plan_key),
        subscription.custom_volume,
        subscription.currency_code,
    )
