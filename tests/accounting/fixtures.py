from typed_time_provider import Microseconds

from app.containers.app import AppContainer
from app.schemas.domain.feature_flags import FeatureFlagDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.feature_flags.constrained_integers import (
    FeatureFlagRolloutPercent,
)
from app.schemas.typings.feature_flags.constrained_strings import (
    FeatureFlagChangeReason,
)
from app.schemas.typings.users.prefixed_id import UserId
from app.utilities.feature_flags.feature_flag_catalog import ACCOUNTING_DOCUMENTS


def enable_documents(
    container: AppContainer, business: BusinessId | None = None, *, enabled: bool = True
) -> None:
    now = Microseconds(1)
    flags = container.repositories.feature_flag_repo()
    flags.save(
        FeatureFlagDocument(
            name=ACCOUNTING_DOCUMENTS,
            is_enabled=enabled,
            rollout_percent=FeatureFlagRolloutPercent(0 if business else 100),
            included_business_ids=[business] if business else [],
            reason=FeatureFlagChangeReason("Offline document test"),
            changed_by=UserId(),
            changed_at=now,
            created_at=now,
            updated_at=now,
        )
    )
