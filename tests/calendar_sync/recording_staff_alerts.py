"""Staff alerts that are only recorded (or fail, when told to)."""

from app.contracts.notifications import (
    StaffAlertFacilitatorContract,
    StaffAlertTextsContract,
)
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.notifications.staff_alerts import StaffAlert
from app.schemas.typings.handoffs.constrained_integers import (
    DeliveredNotificationCount,
)


class RecordingStaffAlerts(StaffAlertFacilitatorContract):
    """Every alert raised with its texts; `fails` makes each one raise."""

    def __init__(self, *, fails: bool = False) -> None:
        self.fails: bool = fails
        self.raised: list[tuple[StaffAlert, StaffAlertTextsContract]] = []

    def alert(
        self,
        business: BusinessDocument,
        alert: StaffAlert,
        texts: StaffAlertTextsContract,
    ) -> DeliveredNotificationCount:
        if self.fails:
            raise RuntimeError(f"alerts of {business.id} are down")

        self.raised.append((alert, texts))
        return DeliveredNotificationCount(1)
