"""The monthly voice package a call was covered by, including past plans."""

from bisect import bisect_right

from typed_time_provider import Microseconds

from app.contracts.registries import PlanRegistryContract
from app.schemas.constants.billing import PlanKey, UsageKind
from app.schemas.domain.billing import (
    SubscriptionDocument,
    UsageEventDocument,
    VoicePackageTerms,
)
from app.schemas.dto.billing import PlanDefinition
from app.schemas.typings.billing.constrained_integers import (
    IncludedDialogs,
    IncludedVoiceMinutes,
    OverageVoiceMinutes,
)
from app.utilities.billing.launch_price_snapshot import LAUNCH_VOLUMES

SECONDS_PER_MINUTE = 60


def voice_package_at(plan: PlanDefinition, instant: Microseconds) -> VoicePackageTerms:
    return VoicePackageTerms(
        effective_at=instant,
        plan_key=plan.key,
        included_voice_minutes=plan.included_voice_minutes,
    )


def voice_package_history(
    subscription: SubscriptionDocument, plans: PlanRegistryContract
) -> list[VoicePackageTerms]:
    """A legacy row proves its current plan only as far back as its last write."""
    terms = subscription.voice_package_history or [
        voice_package_at(plans.get(subscription.plan_key), subscription.updated_at)
    ]
    cutoff = subscription.launch_pricing_at
    if cutoff is None:
        return terms
    # A late first known term cannot establish coverage before its timestamp.
    effective_at = max(cutoff, min(term.effective_at for term in terms))
    at_renewal = max(
        (term for term in reversed(terms) if term.effective_at <= effective_at),
        key=lambda term: term.effective_at,
    )
    launch_minutes = IncludedVoiceMinutes(LAUNCH_VOLUMES[at_renewal.plan_key][0])
    if at_renewal.included_voice_minutes == launch_minutes:
        return terms
    return [
        *terms,
        VoicePackageTerms(
            effective_at=effective_at,
            plan_key=at_renewal.plan_key,
            included_voice_minutes=launch_minutes,
        ),
    ]


def effective_plan(
    subscription: SubscriptionDocument, plans: PlanRegistryContract, now: Microseconds
) -> PlanDefinition:
    plan = plans.get(subscription.plan_key)
    if subscription.launch_pricing_at is None or now >= subscription.launch_pricing_at:
        return plan
    term = max(
        (
            term
            for term in reversed(subscription.voice_package_history)
            if term.effective_at <= now
        ),
        key=lambda term: term.effective_at,
        default=None,
    )
    if term is None or term.included_voice_minutes == LAUNCH_VOLUMES[term.plan_key][0]:
        return plan
    old_dialogs = {PlanKey.CHAT: 1000, PlanKey.VOICE_AND_CHAT: 1500, PlanKey.PLUS: 3000}
    return plan.model_copy(
        update={
            "included_voice_minutes": term.included_voice_minutes,
            "included_dialogs": IncludedDialogs(old_dialogs[term.plan_key]),
        }
    )


def record_voice_package_change(
    subscription: SubscriptionDocument,
    new_plan: PlanDefinition,
    plans: PlanRegistryContract,
    now: Microseconds,
) -> None:
    if subscription.plan_key != new_plan.key:
        subscription.voice_package_history = [
            *(
                subscription.voice_package_history
                or [
                    voice_package_at(
                        plans.get(subscription.plan_key), subscription.updated_at
                    )
                ]
            ),
            voice_package_at(new_plan, now),
        ]


def voice_overage_in_window(
    events: list[UsageEventDocument],
    history: list[VoicePackageTerms],
    start: Microseconds,
    end: Microseconds,
) -> OverageVoiceMinutes:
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

    used = covered = seconds[0]
    for term, additional_seconds in zip(terms, seconds[1:], strict=True):
        used += additional_seconds
        included_seconds = int(term.included_voice_minutes) * SECONDS_PER_MINUTE
        remaining = max(0, included_seconds - covered)
        covered += min(additional_seconds, remaining)
    return OverageVoiceMinutes(-(-(used - covered) // SECONDS_PER_MINUTE))
