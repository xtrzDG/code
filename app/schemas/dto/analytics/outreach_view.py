"""The founder's outreach page: campaign visits, new owners and payments."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.billing import InvoiceStatus
from app.schemas.constants.payments import PaymentProviderMode
from app.schemas.dto.billing import Money
from app.schemas.typings.analytics.constrained_integers import CampaignVisitCount
from app.schemas.typings.analytics.constrained_strings import (
    LandingPath,
    ReferralCode,
    ReferrerHost,
    UtmCampaign,
    UtmMedium,
    UtmSource,
    VisitorUserAgent,
)
from app.schemas.typings.billing.booleans import IsLiveMode
from app.schemas.typings.billing.prefixed_id import InvoiceId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    E164PhoneNumber,
)
from app.schemas.typings.users.constrained_strings import EmailAddress
from app.schemas.typings.users.prefixed_id import UserId


class AdminOutreachQuery(ImmutableDTO):
    """GET /v1/admin/outreach of one signed-in person (a platform admin)."""

    user_id: UserId


class OutreachReferralSummary(ImmutableDTO):
    """
    The visits of one `ref` code (None: links with utm_* only) in the
    last 7 and 30 days, the newest, and the countries most of the last 30
    days came from (`countries`: at most three, most first).
    """

    referral_code: ReferralCode | None = None
    visits_7_days: CampaignVisitCount
    visits_30_days: CampaignVisitCount
    last_visit_at: Microseconds | None = None
    countries: list[CountryCode] = Field(default_factory=list[CountryCode])


class OutreachVisitView(ImmutableDTO):
    """One campaign visit of the public site (`created_at`: when)."""

    created_at: Microseconds
    path: LandingPath
    referral_code: ReferralCode | None = None
    utm_source: UtmSource | None = None
    utm_medium: UtmMedium | None = None
    utm_campaign: UtmCampaign | None = None
    referrer_host: ReferrerHost | None = None
    country_code: CountryCode | None = None
    user_agent: VisitorUserAgent | None = None


class OutreachSignupView(ImmutableDTO):
    """
    An owner who signed up: when, how to reach them (the sign-in e-mail
    or phone), the businesses they created since, and the link they came
    by (from `signup_attribution`).
    """

    user_id: UserId
    signed_up_at: Microseconds
    email: EmailAddress | None = None
    phone_number: E164PhoneNumber | None = None
    business_names: list[BusinessName] = Field(default_factory=list[BusinessName])
    referral_code: ReferralCode | None = None
    utm_source: UtmSource | None = None
    utm_campaign: UtmCampaign | None = None


class OutreachPaymentView(ImmutableDTO):
    """
    A paid invoice: when, whose, how much, its status now, and whether it
    was paid in the provider's live mode (None: not recorded, e.g. paid
    before this was kept or by hand).
    """

    invoice_id: InvoiceId
    business_id: BusinessId
    business_name: BusinessName | None = None
    paid_at: Microseconds
    amount: Money
    status: InvoiceStatus
    is_live_mode: IsLiveMode | None = None


class AdminOutreachView(ImmutableDTO):
    """
    GET /v1/admin/outreach: visits by `ref` code (`referrals`) and the 50
    newest visits (`latest`), the owners who signed up and the invoices
    paid in the last 30 days (100 newest each), and Stripe's mode now
    (`stripe_mode`: live, test or not configured, from the configured
    secret key's prefix; the key itself is never in the answer).
    """

    generated_at: Microseconds
    stripe_mode: PaymentProviderMode
    referrals: list[OutreachReferralSummary]
    latest: list[OutreachVisitView]
    owners: list[OutreachSignupView]
    payments: list[OutreachPaymentView]
