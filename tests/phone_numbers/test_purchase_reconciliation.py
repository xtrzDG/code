"""A carrier purchase with no committed rental is recovered from its receipt."""

from unittest.mock import patch

import pytest

from app.schemas.constants.channels import ChannelKind, ChannelStatus
from app.schemas.domain.channels import ChannelDocument
from app.schemas.dto.phone_numbers.provisioning import (
    PhoneNumberPurchase,
    PhoneNumberRelease,
    ProvisionedPhoneNumber,
)
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.exceptions.phone_number_errors import PhoneNumberUnavailableError
from app.schemas.typings.channels.strings import ChannelExternalId
from app.schemas.typings.messaging.constrained_strings import TwilioAccountSid
from app.schemas.typings.telephony.constrained_strings import PhoneNumberLabel
from tests.phone_numbers.phone_world import AUSTIN_NUMBER, PhoneWorld
from tests.phone_numbers.test_give_back_and_maintenance import maintain


def test_failed_rental_save_returns_carrier_purchase_on_maintenance() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError("disk full")),
        pytest.raises(OSError, match="disk full"),
    ):
        world.rent_austin_number(owner, business)

    [purchase] = world.provisioner.bought
    assert world.phone_number_repo.find_held(business.id) is None
    assert maintain(world) == 1
    [release] = world.provisioner.releases
    assert release.provider_number_id == purchase.provider_number_id
    assert maintain(world) == 0


def test_receipt_store_failure_prevents_purchase() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(world.purchase_intent_repo, "save", side_effect=OSError("disk")),
        pytest.raises(OSError, match="disk"),
    ):
        world.rent_austin_number(owner, business)

    assert world.provisioner.bought == []
    assert maintain(world) == 0


def test_timeout_after_purchase_outage_and_late_visibility_are_recoverable() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    buy = world.provisioner.buy_number

    def lose_reply(request: PhoneNumberPurchase) -> ProvisionedPhoneNumber:
        buy(request)
        raise ExternalServiceError("response lost")

    with (
        patch.object(world.provisioner, "buy_number", side_effect=lose_reply),
        pytest.raises(ExternalServiceError, match="response lost"),
    ):
        world.rent_austin_number(owner, business)

    with patch.object(
        world.provisioner, "find_purchase", side_effect=ExternalServiceError("down")
    ):
        assert maintain(world) == 0
    with patch.object(world.provisioner, "find_purchase", return_value=None):
        assert maintain(world) == 0

    # An owner retry is refused by the carrier without losing the original receipt.
    with pytest.raises(PhoneNumberUnavailableError):
        world.rent_austin_number(owner, business)
    assert len(world.provisioner.bought) == 1
    assert world.provisioner.releases == []

    world.provisioner.is_release_failing = True
    assert maintain(world) == 0
    world.provisioner.is_release_failing = False
    assert maintain(world) == 1
    assert maintain(world) == 0
    assert world.provisioner.inventory == {}


def test_storage_failure_while_recording_release_leaves_number_at_carrier() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError("storage")),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)
    with (
        patch.object(
            world.purchase_intent_repo, "save", side_effect=OSError("storage")
        ),
        pytest.raises(OSError),
    ):
        maintain(world)

    assert world.provisioner.releases == []
    assert maintain(world) == 1
    assert maintain(world) == 0


def test_lost_release_acknowledgement_can_only_retry_the_original_sid() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError("storage")),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)
    release = world.provisioner.release_number

    def lose_reply(request: PhoneNumberRelease) -> None:
        release(request)
        raise ExternalServiceError("response lost")

    with patch.object(world.provisioner, "release_number", side_effect=lose_reply):
        assert maintain(world) == 0

    # The same number was reallocated at the carrier and now has a new SID.
    another = PhoneNumberPurchase(
        phone_number=AUSTIN_NUMBER, label=PhoneNumberLabel("manual")
    )
    replacement = world.provisioner.buy_number(another)
    assert maintain(world) == 1
    assert maintain(world) == 0
    original, retry = world.provisioner.releases
    assert original == retry
    assert original.provider_number_id != replacement.provider_number_id
    assert world.provisioner.inventory == {replacement.provider_number_id: another}


def test_committed_rental_survives_failed_receipt_cleanup() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(
            world.purchase_intent_repo, "discard", side_effect=OSError("storage")
        ),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)

    assert (
        world.rented(business).provider_number_id
        == world.provisioner.bought[0].provider_number_id
    )
    assert maintain(world) == 1
    assert maintain(world) == 0
    assert world.provisioner.releases == []


def test_a_manual_channel_prevents_release_across_businesses() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    other_owner, other = world.owner_and_business("other@example.com")
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError("disk")),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)
    existing = ChannelDocument(
        business_id=other.id,
        kind=ChannelKind.PHONE,
        status=ChannelStatus.CONNECTED,
        external_id=ChannelExternalId(str(AUSTIN_NUMBER)),
        created_at=world.clock.now(),
        updated_at=world.clock.now(),
    )
    world.channel_repo.save(existing)
    assert maintain(world) == 0
    assert world.provisioner.releases == []
    existing.external_id = None
    world.channel_repo.save(existing)
    assert maintain(world) == 1
    world.rent_austin_number(other_owner, other)
    assert maintain(world) == 0
    assert len(world.provisioner.inventory) == 1


def test_changed_account_cannot_acknowledge_the_old_accounts_release() -> None:
    world = PhoneWorld()
    owner, business = world.owner_and_business()
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError("disk")),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)
    world.provisioner.is_release_failing = True
    assert maintain(world) == 0

    # The operator replaced the account. Its DELETE would return "not found".
    with (
        patch.object(
            world.provisioner,
            "carrier_account",
            return_value=TwilioAccountSid("AC" + "f" * 32),
        ),
        patch.object(world.provisioner, "release_number") as wrong_account,
    ):
        assert maintain(world) == 0
        wrong_account.assert_not_called()
    world.provisioner.is_release_failing = False
    assert maintain(world) == 1
    assert maintain(world) == 0
