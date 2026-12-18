from collections.abc import Iterator

import pytest

from app.containers.app import AppContainer
from tests.e2e.harness import Workshop, start_workshop
from tests.e2e.workshop_container import replace_provider
from tests.phone_numbers.provisioner_fakes import FakePhoneNumberProvisioner


@pytest.fixture
def carrier() -> FakePhoneNumberProvisioner:
    return FakePhoneNumberProvisioner()


@pytest.fixture
def workshop(carrier: FakePhoneNumberProvisioner) -> Iterator[Workshop]:
    def use_the_fake_carrier(container: AppContainer) -> None:
        replace_provider(container.adapters.calls.phone_number_provisioner, carrier)

    workshop = start_workshop(prepare=use_the_fake_carrier)
    with workshop.client:
        yield workshop
