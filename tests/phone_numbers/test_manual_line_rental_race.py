"""A manual connection owns its line through commit while the orphan sweep waits."""

import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import AbstractContextManager
from unittest.mock import patch

import pytest

from app.adapters.locks.in_memory_advisory_lock_adapter import (
    InMemoryAdvisoryLockAdapter,
)
from app.registries.locks.phone_line_lock_registry import PhoneLineLockRegistry
from app.schemas.constants.channels import ChannelKind
from app.schemas.domain.channels import ChannelDocument
from app.schemas.dto.phone_numbers.provisioning import (
    PhoneNumberPurchase,
    PhoneNumberRelease,
)
from app.schemas.typings.channels.strings import ChannelExternalId
from app.schemas.typings.localization.constrained_strings import E164PhoneNumber
from app.schemas.typings.telephony.strings import ProviderPhoneNumberId
from tests.phone_numbers.phone_line_channels import PhoneLineChannels
from tests.phone_numbers.phone_world import AUSTIN_NUMBER, PhoneWorld
from tests.phone_numbers.test_give_back_and_maintenance import maintain

WAIT = 10.0


class ObservedLock(PhoneLineLockRegistry):
    def __init__(self, prefix: str, arrived: threading.Event) -> None:
        super().__init__(InMemoryAdvisoryLockAdapter())
        self.prefix = prefix
        self.arrived = arrived

    def lock_number(
        self, number: E164PhoneNumber, *, through_commit: bool = False
    ) -> AbstractContextManager[object]:
        if threading.current_thread().name.startswith(self.prefix):
            self.arrived.set()
        return super().lock_number(number, through_commit=through_commit)


def test_manual_connection_committing_first_is_protected_across_businesses() -> None:
    saving, allow_save, sweep_arrived = (threading.Event() for _ in range(3))

    registry = ObservedLock("sweep", sweep_arrived)
    world = PhoneWorld(phone_line_lock=registry)
    owner, business = world.owner_and_business()
    other_owner, other = world.owner_and_business("other@example.com")
    channels = PhoneLineChannels(world)
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)

    save = world.channel_repo.save
    release = world.provisioner.release_number

    def paused_save(channel: ChannelDocument) -> None:
        saving.set()
        assert allow_save.wait(WAIT)
        save(channel)

    def observed_release(request: PhoneNumberRelease) -> None:
        sweep_arrived.set()
        release(request)

    with (
        patch.object(world.channel_repo, "save", side_effect=paused_save),
        patch.object(world.provisioner, "release_number", side_effect=observed_release),
        ThreadPoolExecutor(max_workers=1) as owner_thread,
        ThreadPoolExecutor(max_workers=1, thread_name_prefix="sweep") as worker,
    ):
        binding = owner_thread.submit(
            channels.connect_phone, other_owner, other, str(AUSTIN_NUMBER)
        )
        assert saving.wait(WAIT)
        sweep = worker.submit(maintain, world)
        try:
            assert sweep_arrived.wait(WAIT)
        finally:
            allow_save.set()
        binding.result(timeout=WAIT)
        assert sweep.result(timeout=WAIT) == 0
    assert world.provisioner.releases == []
    assert maintain(world) == 0


def test_manual_binding_waits_for_an_orphan_return_already_checking_inventory() -> None:
    checking, finish_lookup, manual_arrived = (threading.Event() for _ in range(3))
    registry = ObservedLock("owner", manual_arrived)
    world = PhoneWorld(phone_line_lock=registry)
    owner, business = world.owner_and_business()
    other_owner, other = world.owner_and_business("other@example.com")
    channels = PhoneLineChannels(world)
    with (
        patch.object(world.phone_number_repo, "save", side_effect=OSError),
        pytest.raises(OSError),
    ):
        world.rent_austin_number(owner, business)

    lookup = world.provisioner.find_purchase
    release = world.provisioner.release_number
    save = world.channel_repo.save

    def paused_lookup(request: PhoneNumberPurchase) -> ProviderPhoneNumberId | None:
        checking.set()
        assert finish_lookup.wait(WAIT)
        return lookup(request)

    def completed_save(channel: ChannelDocument) -> None:
        save(channel)
        manual_arrived.set()

    def checked_release(request: PhoneNumberRelease) -> None:
        assert (
            world.channel_repo.find_by_external_id(
                ChannelKind.PHONE, ChannelExternalId(str(AUSTIN_NUMBER))
            )
            is None
        )
        release(request)

    with (
        patch.object(world.provisioner, "find_purchase", side_effect=paused_lookup),
        patch.object(world.provisioner, "release_number", side_effect=checked_release),
        patch.object(world.channel_repo, "save", side_effect=completed_save),
        ThreadPoolExecutor(max_workers=1) as worker,
        ThreadPoolExecutor(max_workers=1, thread_name_prefix="owner") as owner_thread,
    ):
        sweep = worker.submit(maintain, world)
        assert checking.wait(WAIT)
        binding = owner_thread.submit(
            channels.connect_phone, other_owner, other, str(AUSTIN_NUMBER)
        )
        try:
            assert manual_arrived.wait(WAIT)
        finally:
            finish_lookup.set()
        assert sweep.result(timeout=WAIT) == 1
        binding.result(timeout=WAIT)
    assert len(world.provisioner.releases) == 1
    assert maintain(world) == 0
