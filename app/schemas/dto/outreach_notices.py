"""
What the platform team hears about a new owner's payment, and the daily
summary of the founder's outreach.
"""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.payments import PaymentProvider, PaymentProviderMode
from app.schemas.dto.analytics.campaign_visit_counts import CampaignVisitTally
from app.schemas.dto.analytics.outreach_view import (
    OutreachPaymentView,
    OutreachSignupView,
)
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.booleans import IsLiveMode
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.localization.constrained_strings import TimezoneName


class PaymentNotice(ImmutableDTO):
    """
    A provider's payment that paid a business's invoices: whose, how much,
    through which provider and in which mode (None: not known).
    """

    business_id: BusinessId
    business_name: BusinessName | None = None
    amount: Money | None = None
    provider: PaymentProvider
    is_live_mode: IsLiveMode | None = None


class OutreachDailySummary(ImmutableDTO):
    """
    One day of the founder's outreach for the team's morning e-mail: the
    period (from `window_start` up to `window_end`, shown in `time_zone`),
    Stripe's mode now, the campaign visits per `ref` code (None: utm_* only),
    the owners who signed up and the invoices paid in the period.
    """

    time_zone: TimezoneName
    window_start: Microseconds
    window_end: Microseconds
    stripe_mode: PaymentProviderMode
    visits: list[CampaignVisitTally] = Field(default_factory=list[CampaignVisitTally])
    signups: list[OutreachSignupView] = Field(default_factory=list[OutreachSignupView])
    payments: list[OutreachPaymentView] = Field(
        default_factory=list[OutreachPaymentView]
    )
