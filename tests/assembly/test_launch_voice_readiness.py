"""A missing provider need not stop the first publication of a chat widget."""

import pytest

from app.schemas.constants.assistants import AssistantVersionStatus
from app.schemas.constants.billing import PlanKey
from app.schemas.constants.channels import ChannelStatus
from app.schemas.exceptions.application_errors import ConflictError
from app.schemas.typings.platform.constrained_strings import EnvironmentVariableName
from tests.assembly.georgian_restaurant_seed import seed_georgian_restaurant
from tests.assembly.publish_helpers import ready_version
from tests.assembly.testbed import AssemblyTestbed
from tests.assembly.voice_resync_helpers import connect_phone_line


@pytest.mark.parametrize("key", list(PlanKey))
def test_every_volume_can_launch_a_widget_before_voice(key: PlanKey) -> None:
    bed = AssemblyTestbed(environment={"APP_ENV": "production"})
    business = seed_georgian_restaurant(bed, key)
    bed.voice_provisioner.missing_settings = [
        EnvironmentVariableName("ELEVENLABS_API_KEY")
    ]
    draft = ready_version(bed, business)

    result = bed.publish(business.id, draft.id)
    assert result.status is AssistantVersionStatus.PUBLISHED
    assert result.voice_agent_id is None
    assert not bed.voice_provisioner.specs


@pytest.mark.parametrize("status", [ChannelStatus.ERROR, ChannelStatus.PENDING])
def test_a_requested_phone_is_never_silently_bypassed(status: ChannelStatus) -> None:
    bed = AssemblyTestbed(environment={"APP_ENV": "production"})
    business = seed_georgian_restaurant(bed, PlanKey.CHAT)
    connect_phone_line(bed.channel_repo, business.id, status)
    bed.voice_provisioner.missing_settings = [
        EnvironmentVariableName("ELEVENLABS_API_KEY")
    ]
    draft = ready_version(bed, business)
    with pytest.raises(ConflictError, match="Phone calls are not available"):
        bed.publish(business.id, draft.id)
    assert bed.business(business.id).published_assistant_version_id is None


def test_a_live_agent_is_preserved_if_settings_disappear() -> None:
    bed = AssemblyTestbed(environment={"APP_ENV": "production"})
    business = seed_georgian_restaurant(bed, PlanKey.CHAT)
    first = ready_version(bed, business)
    live = bed.publish(business.id, first.id)
    assert live.voice_agent_id is not None

    bed.voice_provisioner.missing_settings = [
        EnvironmentVariableName("ELEVENLABS_API_KEY")
    ]
    draft = ready_version(bed, business)
    with pytest.raises(ConflictError, match="Phone calls are not available"):
        bed.publish(business.id, draft.id)
    assert bed.business(business.id).published_assistant_version_id == first.id
    assert bed.version(business.id, first.id).voice_agent_id == live.voice_agent_id
