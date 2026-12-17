from base_pydantic_schemas import BaseDocument
from pydantic import Field

from app.schemas.typings.analytics.constrained_strings import (
    LandingPath,
    ReferralCode,
    ReferrerHost,
    UtmCampaign,
    UtmContent,
    UtmMedium,
    UtmSource,
    UtmTerm,
    VisitorUserAgent,
)
from app.schemas.typings.analytics.prefixed_id import CampaignVisitId
from app.schemas.typings.localization.constrained_strings import CountryCode


class CampaignVisitDocument(BaseDocument):
    """
    One visit of a public page by a campaign link (a `ref` code or utm_*
    in its address, POST /v1/site/campaign-visits), for the founder's
    outreach page: when (`created_at`), the page (path only), the link's
    code and campaign, the referring site (host only), the visitor's
    country (Cloudflare's guess) and browser. Never the address, never a
    cookie; every visit is purged after 90 days.
    """

    id: CampaignVisitId = Field(default_factory=CampaignVisitId)
    path: LandingPath
    referral_code: ReferralCode | None = None
    utm_source: UtmSource | None = None
    utm_medium: UtmMedium | None = None
    utm_campaign: UtmCampaign | None = None
    utm_term: UtmTerm | None = None
    utm_content: UtmContent | None = None
    referrer_host: ReferrerHost | None = None
    country_code: CountryCode | None = None
    user_agent: VisitorUserAgent | None = None
