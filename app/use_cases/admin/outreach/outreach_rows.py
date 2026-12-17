"""The rows of the founder's outreach page, from stored documents."""

from collections import defaultdict
from collections.abc import Sequence

from app.schemas.constants.analytics import ProductEventName
from app.schemas.domain.billing import InvoiceDocument
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.users import UserDocument
from app.schemas.dto.analytics.campaign_visit_counts import CampaignVisitTally
from app.schemas.dto.analytics.outreach_view import (
    OutreachPaymentView,
    OutreachReferralSummary,
    OutreachSignupView,
    OutreachVisitView,
)
from app.schemas.dto.billing import Money
from app.schemas.typings.analytics.constrained_integers import CampaignVisitCount
from app.schemas.typings.analytics.constrained_strings import ReferralCode
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.localization.constrained_strings import CountryCode
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.schemas.typings.users.prefixed_id import UserId

TOP_COUNTRIES: int = 3
# The events that tell who signed up and which businesses they created.
SIGNUP_EVENTS: tuple[ProductEventName, ...] = (
    ProductEventName.SIGNED_UP,
    ProductEventName.BUSINESS_CREATED,
)


def referral_summaries(
    last_30_days: Sequence[CampaignVisitTally],
    last_7_days: Sequence[CampaignVisitTally],
    by_country: Sequence[CampaignVisitTally],
) -> list[OutreachReferralSummary]:
    """One summary per code seen in 30 days, the most visited first."""

    week: dict[ReferralCode | None, CampaignVisitTally] = {
        tally.referral_code: tally for tally in last_7_days
    }
    countries: dict[ReferralCode | None, list[CampaignVisitTally]] = defaultdict(list)
    for tally in by_country:
        if tally.country_code is not None:
            countries[tally.referral_code].append(tally)

    summaries: list[OutreachReferralSummary] = []
    for tally in last_30_days:
        seven: CampaignVisitTally | None = week.get(tally.referral_code)
        ranked: list[CountryCode] = [
            country.country_code
            for country in sorted(
                countries[tally.referral_code],
                key=lambda country: (-int(country.count), str(country.country_code)),
            )
            if country.country_code is not None
        ]
        summaries.append(
            OutreachReferralSummary(
                referral_code=tally.referral_code,
                visits_7_days=(CampaignVisitCount(0) if seven is None else seven.count),
                visits_30_days=tally.count,
                last_visit_at=tally.last_visit_at,
                countries=ranked[:TOP_COUNTRIES],
            )
        )

    return sorted(
        summaries,
        key=lambda summary: (
            -int(summary.visits_30_days),
            -int(summary.visits_7_days),
            -int(summary.last_visit_at or 0),
        ),
    )


def visit_view(visit: CampaignVisitDocument) -> OutreachVisitView:
    return OutreachVisitView(
        created_at=visit.created_at,
        path=visit.path,
        referral_code=visit.referral_code,
        utm_source=visit.utm_source,
        utm_medium=visit.utm_medium,
        utm_campaign=visit.utm_campaign,
        referrer_host=visit.referrer_host,
        country_code=visit.country_code,
        user_agent=visit.user_agent,
    )


def newest_signups(
    events: Sequence[ProductEventDocument], limit: DocumentQueryLimit
) -> list[UserId]:
    """The people of the newest SIGNED_UP events, newest first, once each."""

    signed_up: dict[UserId, int] = {}
    for event in events:
        if event.name is ProductEventName.SIGNED_UP and event.user_id is not None:
            signed_up[event.user_id] = max(
                int(event.occurred_at), signed_up.get(event.user_id, 0)
            )

    return sorted(signed_up, key=lambda user_id: -signed_up[user_id])[: int(limit)]


def created_businesses(
    events: Sequence[ProductEventDocument],
) -> dict[UserId, list[BusinessId]]:
    """The businesses each person created (BUSINESS_CREATED), oldest first."""

    created: dict[UserId, list[BusinessId]] = defaultdict(list)
    for event in sorted(events, key=lambda event: int(event.occurred_at)):
        if (
            event.name is ProductEventName.BUSINESS_CREATED
            and event.user_id is not None
            and event.business_id is not None
            and event.business_id not in created[event.user_id]
        ):
            created[event.user_id].append(event.business_id)

    return created


def signup_view(
    user: UserDocument,
    business_ids: Sequence[BusinessId],
    names: dict[BusinessId, BusinessName],
) -> OutreachSignupView:
    attribution = user.signup_attribution
    return OutreachSignupView(
        user_id=user.id,
        signed_up_at=user.created_at,
        email=user.email,
        phone_number=user.phone_number,
        business_names=[names[b] for b in business_ids if b in names],
        referral_code=None if attribution is None else attribution.referral_code,
        utm_source=None if attribution is None else attribution.utm_source,
        utm_campaign=None if attribution is None else attribution.utm_campaign,
    )


def payment_view(
    invoice: InvoiceDocument, names: dict[BusinessId, BusinessName]
) -> OutreachPaymentView | None:
    """A paid invoice's row; None for one without its payment time."""

    if invoice.paid_at is None:
        return None

    return OutreachPaymentView(
        invoice_id=invoice.id,
        business_id=invoice.business_id,
        business_name=names.get(invoice.business_id),
        paid_at=invoice.paid_at,
        amount=Money(
            amount_minor=invoice.amount_minor, currency_code=invoice.currency_code
        ),
        status=invoice.status,
        is_live_mode=invoice.is_live_mode,
    )


def business_names(
    businesses: Sequence[BusinessDocument],
) -> dict[BusinessId, BusinessName]:
    return {business.id: business.name for business in businesses}
