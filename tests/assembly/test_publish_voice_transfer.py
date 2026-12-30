"""
The voice agent on publish puts callers through to staff only once the
owner turned transfers on (Settings → Calls; off by default).
"""

import pytest
from typed_time_provider import Microseconds

from app.schemas.constants.billing import PlanKey
from app.schemas.domain.call_settings import CallSettingsDocument
from app.utilities.calls.call_follow_up_keys import call_settings_id_of
from tests.assembly.georgian_restaurant_seed import seed_georgian_restaurant
from tests.assembly.publish_helpers import ready_version
from tests.assembly.testbed import AssemblyTestbed


def test_without_call_settings_the_agent_never_transfers() -> None:
    testbed = AssemblyTestbed()
    business = seed_georgian_restaurant(testbed, PlanKey.VOICE_AND_CHAT)
    version = ready_version(testbed, business)

    testbed.publish(business.id, version.id)

    [spec] = testbed.voice_provisioner.specs
    assert spec.is_staff_transfer_confirmed is False


@pytest.mark.parametrize("is_turned_on", [False, True])
def test_the_voice_agent_puts_callers_through_only_once_the_owner_turned_it_on(
    is_turned_on: bool,
) -> None:
    testbed = AssemblyTestbed()
    business = seed_georgian_restaurant(testbed, PlanKey.VOICE_AND_CHAT)
    version = ready_version(testbed, business)
    testbed.call_settings_repo.save(
        CallSettingsDocument(
            id=call_settings_id_of(business.id),
            business_id=business.id,
            is_staff_transfer_confirmed=is_turned_on,
            created_at=Microseconds(0),
            updated_at=Microseconds(0),
        )
    )

    testbed.publish(business.id, version.id)

    [spec] = testbed.voice_provisioner.specs
    assert spec.is_staff_transfer_confirmed is is_turned_on
