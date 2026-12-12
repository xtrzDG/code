"""
Links that carry a referral code: the platform's own site with `?ref=` (the
code) and `&src=` (where the link was shown). The cabinet's first-touch
cookie keeps both until the visitor signs up.
"""

from urllib.parse import urlencode

from app.schemas.domain.businesses import BusinessDocument
from app.schemas.typings.analytics.constrained_strings import (
    ReferralCode,
    SignupSourceTag,
)
from app.schemas.typings.referrals.constrained_strings import ReferralLink


def build_referral_link(
    site_url: str, code: ReferralCode, source: SignupSourceTag
) -> ReferralLink:
    """The site's front page with the code and the source tag."""

    query: str = urlencode({"ref": str(code), "src": str(source)})
    return ReferralLink(f"{site_url.rstrip('/')}/?{query}")


def shows_powered_by(business: BusinessDocument) -> bool:
    """The owner may turn the public referral link off on every launch plan."""

    return not business.hides_powered_by
