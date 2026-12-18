"""The parts of an owner's invitation view."""

from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.referrals.program import PoweredByView
from app.schemas.typings.referrals.constrained_strings import ReferralLink


def build_powered_by_view(
    business: BusinessDocument, link: ReferralLink | None
) -> PoweredByView:
    """The link's state: shown unless its owner hid it, and the link."""

    return PoweredByView(
        is_shown=link is not None,
        is_removable=True,
        is_hidden=business.hides_powered_by,
        url=link,
    )
