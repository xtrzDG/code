"""The three launch plans share channels and features and differ by volume."""

from app.registries.billing.local_price_books import (
    EUR_PRICES,
    EURO,
    VOICE_OVERAGE_MINOR,
    build_local_price,
)
from app.schemas.constants.billing import PlanKey, SetupOption
from app.schemas.constants.channels import ChannelKind
from app.schemas.dto.billing import Money, PlanDefinition, SetupOptionFee
from app.schemas.typings.billing.constrained_integers import (
    DiscountPercent,
    GracePeriodDays,
    IncludedDialogs,
    IncludedVoiceMinutes,
    TrialDays,
)
from app.utilities.billing.launch_price_snapshot import LAUNCH_VOLUMES, PLAN_ORDER
from app.utilities.localization.owner_texts import fill_localized_text, owner_text

ANNUAL_DISCOUNT_PERCENT: DiscountPercent = DiscountPercent(15)
TRIAL_DAYS: TrialDays = TrialDays(14)
GRACE_PERIOD_DAYS: GracePeriodDays = GracePeriodDays(7)
MESSAGING_CHANNELS: tuple[ChannelKind, ...] = (
    ChannelKind.WHATSAPP,
    ChannelKind.INSTAGRAM,
    ChannelKind.MESSENGER,
    ChannelKind.TELEGRAM,
    ChannelKind.WEB_CHAT,
)
VOICE_AND_MESSAGING_CHANNELS: tuple[ChannelKind, ...] = (
    ChannelKind.PHONE,
    *MESSAGING_CHANNELS,
)


PLAN_DESCRIPTIONS = {
    key: owner_text(f"plans.{key.value}.description") for key in PLAN_ORDER
}


def launch_plan(key: PlanKey, minutes: int, dialogs: int) -> PlanDefinition:
    monthly, setup, location = EUR_PRICES[key]
    setup_fee = build_local_price(EURO, setup)
    return PlanDefinition(
        key=key,
        names=owner_text(f"plans.{key.value}.name"),
        descriptions=fill_localized_text(
            PLAN_DESCRIPTIONS[key], minutes=str(minutes), dialogs=str(dialogs)
        ),
        monthly_price=build_local_price(EURO, monthly),
        setup_fee=setup_fee,
        included_voice_minutes=IncludedVoiceMinutes(minutes),
        included_dialogs=IncludedDialogs(dialogs),
        overage_price_per_minute=Money(
            amount_minor=VOICE_OVERAGE_MINOR[EURO], currency_code=EURO
        ),
        annual_discount_percent=ANNUAL_DISCOUNT_PERCENT,
        trial_days=TRIAL_DAYS,
        grace_period_days=GRACE_PERIOD_DAYS,
        channels=list(VOICE_AND_MESSAGING_CHANNELS),
        is_voice_included=True,
        setup_fees=[
            SetupOptionFee(
                option=SetupOption.SELF_SERVE, fee=build_local_price(EURO, 0)
            ),
            SetupOptionFee(option=SetupOption.DONE_FOR_YOU, fee=setup_fee),
        ],
        additional_location_monthly_price=build_local_price(EURO, location),
    )


PLAN_DEFINITIONS = tuple(
    launch_plan(key, minutes, dialogs)
    for key, (minutes, dialogs) in LAUNCH_VOLUMES.items()
)
