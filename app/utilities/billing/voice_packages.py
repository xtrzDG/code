"""The monthly voice package a call was covered by, including past plans."""

from bisect import bisect_right

from typed_time_provider import Microseconds

from app.contracts.registries import PlanRegistryContract
from app.schemas.constants.billing import UsageKind
from app.schemas.domain.billing import (
    SubscriptionDocument,
    UsageEventDocument,
    VoicePackageTerms,
    VolumePackage,
)
from app.schemas.dto.billing import PlanDefinition
from app.schemas.typings.billing.constrained_integers import OverageVoiceMinutes

SECONDS_PER_MINUTE = 60


def voice_package_at(
    plan: PlanDefinition, instant: Microseconds, package: VolumePackage | None = None
) -> VoicePackageTerms:
    return VoicePackageTerms(
        effective_at=instant,
        plan_key=plan.key,
        included_voice_minutes=plan.included_voice_minutes
        if package is None
        else package.minutes,
        custom_volume=package,
    )


def voice_package_history(
    subscription: SubscriptionDocument, plans: PlanRegistryContract
) -> list[VoicePackageTerms]:
    """A legacy row proves its current plan only as far back as its last write."""
    return subscription.voice_package_history or [
        voice_package_at(
            plans.get(subscription.plan_key),
            subscription.updated_at,
            subscription.custom_volume,
        )
    ]


def record_voice_package_change(
    subscription: SubscriptionDocument,
    new_plan: PlanDefinition,
    plans: PlanRegistryContract,
    now: Microseconds,
    package: VolumePackage | None = None,
) -> None:
    if subscription.plan_key != new_plan.key or subscription.custom_volume != package:
        subscription.voice_package_history = [
            *voice_package_history(subscription, plans),
            voice_package_at(new_plan, now, package),
        ]


def voice_overage_in_window(
    events: list[UsageEventDocument],
    history: list[VoicePackageTerms],
    start: Microseconds,
    end: Microseconds,
) -> OverageVoiceMinutes:
    parts = extra_minutes_by_package(events, history, start, end)
    return OverageVoiceMinutes(sum(int(quantity) for _, quantity in parts))


def extra_minutes_by_package(
    events: list[UsageEventDocument],
    history: list[VoicePackageTerms],
    start: Microseconds,
    end: Microseconds,
) -> list[tuple[VoicePackageTerms, OverageVoiceMinutes]]:
    """Apply the remaining monthly allowance only to calls under those terms.
    A change neither revokes prior coverage nor cancels accrued overage.
    Use occurrence times, including for late telemetry.
    Usage before the first trustworthy plan is never charged automatically.
    """
    terms = sorted(
        (term for term in history if term.effective_at < end),
        key=lambda t: t.effective_at,
    )
    starts = [term.effective_at for term in terms]
    seconds = [0] * (len(terms) + 1)
    for event in events:
        if event.kind is UsageKind.VOICE_SECONDS and start <= event.occurred_at < end:
            seconds[bisect_right(starts, event.occurred_at)] += int(event.quantity)

    parts: list[tuple[VoicePackageTerms, OverageVoiceMinutes]] = []
    billed = 0
    used = covered = seconds[0]
    for term, additional_seconds in zip(terms, seconds[1:], strict=True):
        used += additional_seconds
        included_seconds = int(term.included_voice_minutes) * SECONDS_PER_MINUTE
        remaining = max(0, included_seconds - covered)
        covered += min(additional_seconds, remaining)
        cumulative = -(-(used - covered) // SECONDS_PER_MINUTE)
        if cumulative > billed:
            parts.append((term, OverageVoiceMinutes(cumulative - billed)))
            billed = cumulative
    return parts
