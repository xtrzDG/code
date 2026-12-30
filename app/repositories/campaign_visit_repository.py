from typed_time_provider import Microseconds

from app.contracts.document_store import DocumentCollectionAdapterContract
from app.contracts.repositories.analytics_repositories import (
    CampaignVisitRepoContract,
)
from app.repositories.document_queries import CREATED_AT_FIELD, time_range
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.dto.analytics.campaign_visit_counts import CampaignVisitTally
from app.schemas.dto.storage_aggregates import DocumentAggregation, DocumentGroupCount
from app.schemas.dto.storage_queries import DocumentFilter
from app.schemas.typings.analytics.constrained_integers import CampaignVisitCount
from app.schemas.typings.analytics.constrained_strings import ReferralCode
from app.schemas.typings.localization.constrained_strings import CountryCode
from app.schemas.typings.storage.constrained_integers import (
    DocumentCount,
    DocumentQueryLimit,
)
from app.schemas.typings.storage.constrained_strings import DocumentFieldPath
from app.schemas.typings.storage.strings import DocumentFieldText

REFERRAL_CODE_FIELD: DocumentFieldPath = DocumentFieldPath("referral_code")
COUNTRY_CODE_FIELD: DocumentFieldPath = DocumentFieldPath("country_code")


class CampaignVisitRepository(CampaignVisitRepoContract):
    """
    The public site's campaign visits (platform-wide), counted per `ref`
    code (and country) by the database, the newest listed, purged by age
    (indexed, migration 1268).
    """

    def __init__(
        self,
        collection: DocumentCollectionAdapterContract[CampaignVisitDocument],
    ) -> None:
        self._collection: DocumentCollectionAdapterContract[CampaignVisitDocument] = (
            collection
        )

    def add(self, visit: CampaignVisitDocument) -> None:
        self._collection.upsert(str(visit.id), visit)

    def count_by_referral(
        self, recorded_from: Microseconds, recorded_before: Microseconds
    ) -> list[CampaignVisitTally]:
        groups: list[DocumentGroupCount] = self._count(
            recorded_from, recorded_before, (REFERRAL_CODE_FIELD,)
        )
        return [
            CampaignVisitTally(
                referral_code=read_referral_code(group.values[0]),
                count=CampaignVisitCount(int(group.count)),
                last_visit_at=(
                    None if group.latest is None else Microseconds(int(group.latest))
                ),
            )
            for group in groups
        ]

    def count_by_referral_and_country(
        self, recorded_from: Microseconds, recorded_before: Microseconds
    ) -> list[CampaignVisitTally]:
        groups: list[DocumentGroupCount] = self._count(
            recorded_from, recorded_before, (REFERRAL_CODE_FIELD, COUNTRY_CODE_FIELD)
        )
        return [
            CampaignVisitTally(
                referral_code=read_referral_code(group.values[0]),
                country_code=read_country_code(group.values[1]),
                count=CampaignVisitCount(int(group.count)),
            )
            for group in groups
        ]

    def list_latest(
        self, recorded_from: Microseconds, limit: DocumentQueryLimit
    ) -> list[CampaignVisitDocument]:
        return self._collection.list_by_range(
            time_range(CREATED_AT_FIELD, starting_at=recorded_from),
            is_descending=True,
            limit=limit,
        )

    def delete_recorded_before(self, cutoff: Microseconds) -> DocumentCount:
        return self._collection.delete_by_range(
            time_range(CREATED_AT_FIELD, ending_before=cutoff)
        )

    def _count(
        self,
        recorded_from: Microseconds,
        recorded_before: Microseconds,
        group_by: tuple[DocumentFieldPath, ...],
    ) -> list[DocumentGroupCount]:
        return self._collection.count_by(
            DocumentAggregation(
                where=DocumentFilter(
                    ranges=(
                        time_range(
                            CREATED_AT_FIELD,
                            starting_at=recorded_from,
                            ending_before=recorded_before,
                        ),
                    )
                ),
                group_by=group_by,
                latest_of=CREATED_AT_FIELD,
            )
        )


def read_referral_code(value: DocumentFieldText | None) -> ReferralCode | None:
    """A grouped code; None for none (or one a newer release wrote differently)."""

    try:
        return None if value is None else ReferralCode(str(value))
    except ValueError:
        return None


def read_country_code(value: DocumentFieldText | None) -> CountryCode | None:
    try:
        return None if value is None else CountryCode(str(value))
    except ValueError:
        return None
