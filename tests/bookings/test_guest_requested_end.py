"""A booking must end on the day and at the time the guest asked for."""

import pytest

from app.schemas.constants.channels import ChannelKind
from app.schemas.dto.bookings import CreateBookingCommand
from app.schemas.exceptions.application_errors import ValidationFailedError
from app.schemas.typings.bookings.constrained_integers import (
    BookingDurationMinutes,
    NightCount,
    PartySize,
)
from app.schemas.typings.bookings.constrained_strings import LocalDate, LocalTimeOfDay
from app.schemas.typings.contacts.strings import ContactName
from app.schemas.typings.knowledge.strings import ServiceReference
from app.schemas.typings.localization.constrained_strings import LanguageTag
from tests.bookings.hotel_fixture import GuestHouse
from tests.bookings.salon_fixture import TOMORROW, Salon
from tests.operations.builders import seconds


def haircut(salon: Salon, end: str, minutes: int) -> CreateBookingCommand:
    return CreateBookingCommand(
        business_id=salon.business.id,
        contact_id=salon.contact.id,
        contact_name=ContactName("Ana"),
        service_reference=ServiceReference("Haircut"),
        resource_id=salon.nino.id,
        date=LocalDate(TOMORROW),
        time=LocalTimeOfDay("12:00"),
        duration_minutes=BookingDurationMinutes(minutes),
        guest_end_time=LocalTimeOfDay(end),
        party_size=PartySize(1),
        source_channel=ChannelKind.WEB_CHAT,
        language=LanguageTag("en"),
    )


def test_guest_requested_hour_cannot_be_shortened_to_the_catalog_service() -> None:
    salon = Salon()
    command = haircut(salon, "13:00", 60)
    with pytest.raises(ValidationFailedError):
        salon.world.create_booking().run(command)
    assert salon.world.bookings_of(salon.business.id) == []


def test_guest_gets_the_confirmed_end_excluding_the_staff_buffer() -> None:
    salon = Salon()
    result = salon.world.create_booking().run(haircut(salon, "12:45", 45))
    booking = result.booking
    assert (booking.date, booking.time, booking.end_date, booking.end_time) == (
        TOMORROW,
        "12:00",
        TOMORROW,
        "12:45",
    )
    (stored,) = salon.world.bookings_of(salon.business.id)
    assert stored.id == booking.id and stored.service_item_id == salon.haircut.id
    assert int(stored.ends_at) == seconds(f"{TOMORROW}T12:45:00+04:00")
    assert stored.buffer_minutes == 15


def test_an_overnight_checkout_cannot_satisfy_an_end_on_the_day_of_arrival() -> None:
    house = GuestHouse()
    command = CreateBookingCommand(
        business_id=house.business.id,
        contact_id=house.contact.id,
        contact_name=ContactName("Lena"),
        service_reference=ServiceReference("Deluxe room"),
        date=LocalDate(TOMORROW),
        time=LocalTimeOfDay("14:00"),
        duration_minutes=BookingDurationMinutes(1320),
        nights=NightCount(1),
        guest_end_time=LocalTimeOfDay("12:00"),
        party_size=PartySize(2),
        source_channel=ChannelKind.WEB_CHAT,
        language=LanguageTag("en"),
    )
    with pytest.raises(ValidationFailedError):
        house.world.create_booking().run(command)
    assert house.world.bookings_of(house.business.id) == []

    # The exact same request without a same-day constraint is a valid 22-hour stay.
    overnight = (
        house.world.create_booking()
        .run(command.model_copy(update={"guest_end_time": None}))
        .booking
    )
    assert (overnight.date, overnight.time, overnight.end_date, overnight.end_time) == (
        TOMORROW,
        "14:00",
        "2026-10-07",
        "12:00",
    )
    (stored,) = house.world.bookings_of(house.business.id)
    assert stored.ends_at - stored.starts_at == 1320 * 60
