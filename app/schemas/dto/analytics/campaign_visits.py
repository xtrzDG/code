"""A visit of the public site by a campaign link, as the cabinet reports it."""

from typing import Self

from base_pydantic_schemas import ImmutableDTO
from pydantic import model_validator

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
from app.schemas.typings.compliance.strings import ClientIpAddress
from app.schemas.typings.localization.constrained_strings import CountryCode


class CampaignVisitRequest(ImmutableDTO):
    """
    HTTP body of POST /v1/site/campaign-visits: the public page (path
    only) opened by a link with a `ref` code or a utm_* campaign (at least
    one of them), the referring site (host only), the visitor's country
    (Cloudflare's CF-IPCountry) and browser (User-Agent, cut to 300).
    """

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

    @model_validator(mode="after")
    def require_a_campaign(self) -> Self:
        campaign = (
            self.referral_code,
            self.utm_source,
            self.utm_medium,
            self.utm_campaign,
            self.utm_term,
            self.utm_content,
        )
        if all(value is None for value in campaign):
            raise ValueError("A campaign visit names a ref code or a utm_* value.")

        return self


class CampaignVisitCommand(ImmutableDTO):
    """A reported visit with the address it came from (for the rate limit only)."""

    visit: CampaignVisitRequest
    client_ip_address: ClientIpAddress | None = None


class CampaignVisitReceipt(ImmutableDTO):
    """The kept visit (its id)."""

    id: CampaignVisitId
