"""The guest's copied confirmation uses their regional clock on the saved local time."""

import pytest

from app.schemas.typings.localization.constrained_strings import CountryCode
from tests.operations.booked_restaurant import BookedRestaurant


@pytest.mark.parametrize(
    ("country", "language", "clock"),
    [
        ("US", "en", "4:00 PM"),
        ("GB", "en", "16:00"),
        ("US", "en-GB", "16:00"),
        ("GB", "en-US", "4:00 PM"),
        ("FR", "fr", "16:00"),
        ("GE", "en", "16:00"),
    ],
)
def test_owner_move_returns_a_guest_message_with_regional_local_time(
    country: str, language: str, clock: str
) -> None:
    restaurant = BookedRestaurant()
    restaurant.business.country_code = CountryCode(country)
    restaurant.world.business_repo.save(restaurant.business)

    text = restaurant.reschedule(
        "2026-10-07", "16:00", booking_id=restaurant.dinner.id, language=language
    )

    assert clock in text
