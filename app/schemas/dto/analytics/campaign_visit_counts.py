from base_pydantic_schemas import ImmutableDTO
from typed_time_provider import Microseconds

from app.schemas.typings.analytics.constrained_integers import CampaignVisitCount
from app.schemas.typings.analytics.constrained_strings import ReferralCode
from app.schemas.typings.localization.constrained_strings import CountryCode


class CampaignVisitTally(ImmutableDTO):
    """
    How many campaign visits of a period one `ref` code (None: utm_* only)
    had, from one country when counted per country (None: unknown), and
    when the newest was.
    """

    referral_code: ReferralCode | None = None
    country_code: CountryCode | None = None
    count: CampaignVisitCount
    last_visit_at: Microseconds | None = None
