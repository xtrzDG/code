from base_pydantic_schemas import ImmutableDTO
from typed_time_provider import Microseconds

from app.schemas.dto.catalog.plan_quotes import QuotedMoney


class RentalChargeEstimate(ImmutableDTO):
    """Next billable rental month. The amount awaits an unavailable exchange rate."""

    starts_at: Microseconds
    amount: QuotedMoney | None = None
