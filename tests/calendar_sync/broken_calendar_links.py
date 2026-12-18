"""Calendar settings that cannot be read: storage fails under a refresh."""

from typing import NoReturn

from app.schemas.typings.businesses.prefixed_id import BusinessId


class BrokenCalendarLinks:
    """Stands in for the facilitator's link repository; every read raises."""

    def list_by_business(self, business_id: BusinessId) -> NoReturn:
        raise RuntimeError(f"storage hiccup reading {business_id}")
