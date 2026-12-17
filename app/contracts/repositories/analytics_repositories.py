"""
Persistence contracts of the founder's growth analytics: the owners'
product events, the cabinet's Web Vitals and the public site's campaign
visits. All are platform-wide (a sign-in names no business; the metrics
read every business).
"""

from collections.abc import Sequence
from typing import Protocol

from typed_time_provider import Microseconds

from app.contracts.repo_contract import RepoContract
from app.schemas.constants.analytics import ProductEventName, WebVitalName
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.web_vitals import WebVitalSampleDocument
from app.schemas.dto.analytics.campaign_visit_counts import CampaignVisitTally
from app.schemas.dto.analytics.web_vital_counts import WebVitalBucketCount
from app.schemas.typings.analytics.constrained_integers import WebVitalValue
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.booleans import IsDocumentInserted
from app.schemas.typings.storage.constrained_integers import (
    DocumentCount,
    DocumentQueryLimit,
)


class ProductEventRepoContract(RepoContract, Protocol):
    def record(self, event: ProductEventDocument) -> IsDocumentInserted:
        """
        Store the event; one whose id is taken already (a once-only step
        recorded again, also by another process) changes nothing. True when
        it was new.
        """
        raise NotImplementedError

    def list_named(
        self,
        names: Sequence[ProductEventName],
        occurred_from: Microseconds | None,
        occurred_before: Microseconds,
    ) -> list[ProductEventDocument]:
        """
        The events of these names that happened from `occurred_from` (from
        the beginning when None) until before `occurred_before`, oldest
        first (indexed by name and time).
        """
        raise NotImplementedError

    def list_by_business(
        self, business_id: BusinessId, limit: DocumentQueryLimit
    ) -> list[ProductEventDocument]:
        """
        The business's events (its owner's steps with it: a few dozen in its
        life), at most `limit`, in write order (the business index).
        """
        raise NotImplementedError


class WebVitalSampleRepoContract(RepoContract, Protocol):
    def add_many(self, samples: Sequence[WebVitalSampleDocument]) -> None:
        """Store one reported batch in one write."""
        raise NotImplementedError

    def count_buckets(
        self,
        metric: WebVitalName,
        recorded_from: Microseconds,
        recorded_before: Microseconds,
        bucket_starts: Sequence[WebVitalValue],
    ) -> list[WebVitalBucketCount]:
        """
        Samples of one vital recorded in the period, counted per route,
        device class and value bucket by the database (no sample is read).
        """
        raise NotImplementedError

    def delete_recorded_before(self, cutoff: Microseconds) -> DocumentCount:
        """Delete the samples recorded before `cutoff`; how many."""
        raise NotImplementedError


class CampaignVisitRepoContract(RepoContract, Protocol):
    def add(self, visit: CampaignVisitDocument) -> None:
        """Store one visit."""
        raise NotImplementedError

    def count_by_referral(
        self, recorded_from: Microseconds, recorded_before: Microseconds
    ) -> list[CampaignVisitTally]:
        """
        Visits of the period per `ref` code with the newest one's time,
        counted by the database (no visit is read).
        """
        raise NotImplementedError

    def count_by_referral_and_country(
        self, recorded_from: Microseconds, recorded_before: Microseconds
    ) -> list[CampaignVisitTally]:
        """Visits of the period per `ref` code and country (database counts)."""
        raise NotImplementedError

    def list_latest(
        self, recorded_from: Microseconds, limit: DocumentQueryLimit
    ) -> list[CampaignVisitDocument]:
        """The newest visits recorded from `recorded_from`, newest first."""
        raise NotImplementedError

    def delete_recorded_before(self, cutoff: Microseconds) -> DocumentCount:
        """Delete the visits recorded before `cutoff`; how many."""
        raise NotImplementedError
