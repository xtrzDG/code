"""Explicit retired capability for negative tests. All launch plans have voice."""

import pytest

from app.schemas.constants.billing import PlanKey
from app.schemas.constants.channels import ChannelKind
from app.schemas.dto.billing import PlanDefinition
from tests.assembly.testbed import AssemblyTestbed


def legacy_chat(testbed: AssemblyTestbed, monkeypatch: pytest.MonkeyPatch) -> None:
    original = testbed.plan_registry.get

    def without_voice(plan_key: PlanKey) -> PlanDefinition:
        plan = original(plan_key)
        if plan_key is not PlanKey.CHAT:
            return plan
        return plan.model_copy(
            update={
                "is_voice_included": False,
                "channels": [c for c in plan.channels if c is not ChannelKind.PHONE],
            }
        )

    monkeypatch.setattr(testbed.plan_registry, "get", without_voice)
