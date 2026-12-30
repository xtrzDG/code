"""
The platform alert rules: the code's copy of ops/alerts/*.yaml (a test
keeps both the same, so a threshold is changed in one reviewed place and
the code follows). A rule fires when its figure is above its threshold.
"""

from collections.abc import Mapping

from app.schemas.constants.incidents import IncidentSeverity
from app.schemas.constants.monitoring import AlertUnit, PlatformAlertCode
from app.schemas.dto.platform_alerts import PlatformAlertRule
from app.schemas.typings.monitoring.constrained_integers import (
    AlertThreshold,
    AlertVolumeFloor,
    AlertWindowMinutes,
)
from app.schemas.typings.monitoring.constrained_strings import AlertRunbookPath
from app.schemas.typings.monitoring.strings import AlertRuleSummary
from app.use_cases.admin.alerts.abuse_alert_rules import ABUSE_ALERT_RULES
from app.use_cases.admin.alerts.audit_alert_rules import AUDIT_ALERT_RULES
from app.use_cases.admin.alerts.burn_rate_rules import BURN_RATE_RULES
from app.use_cases.admin.alerts.platform_health_alert_rules import (
    PLATFORM_HEALTH_ALERT_RULES,
)
from app.utilities.monitoring.signal_windows import SIGNAL_WINDOW_MINUTES
from app.utilities.quality.quality_trend import QUALITY_DROP_FLOOR, QUALITY_DROP_PERCENT

RUNBOOKS: str = "docs/operations/runbooks/"
CHECK_INTERVAL_MINUTES: AlertWindowMinutes = AlertWindowMinutes(5)
HOUR_MINUTES: AlertWindowMinutes = AlertWindowMinutes(60)
DAY_MINUTES: AlertWindowMinutes = AlertWindowMinutes(24 * 60)


def _rule(
    code: PlatformAlertCode,
    severity: IncidentSeverity,
    summary: str,
    threshold: int,
    unit: AlertUnit,
    window_minutes: AlertWindowMinutes,
    runbook: str,
    volume_floor: int = 0,
) -> PlatformAlertRule:
    return PlatformAlertRule(
        code=code,
        severity=severity,
        summary=AlertRuleSummary(summary),
        threshold=AlertThreshold(threshold),
        unit=unit,
        window_minutes=window_minutes,
        volume_floor=AlertVolumeFloor(volume_floor),
        runbook=AlertRunbookPath(f"{RUNBOOKS}{runbook}"),
    )


PLATFORM_ALERT_RULES: Mapping[PlatformAlertCode, PlatformAlertRule] = {
    rule.code: rule
    for rule in (
        _rule(
            PlatformAlertCode.DEAD_JOBS,
            IncidentSeverity.SEV2,
            "Background jobs ran out of attempts or took their worker down "
            "twice; they wait in the dead letters.",
            0,
            AlertUnit.COUNT,
            CHECK_INTERVAL_MINUTES,
            "stuck-worker.md",
        ),
        _rule(
            PlatformAlertCode.INBOUND_BACKLOG,
            IncidentSeverity.SEV2,
            "The oldest customer message waits for a worker too long.",
            120,
            AlertUnit.SECONDS,
            CHECK_INTERVAL_MINUTES,
            "stuck-worker.md",
        ),
        _rule(
            PlatformAlertCode.OUTBOUND_FAILURES,
            IncidentSeverity.SEV2,
            "Replies and staff notifications fail for good.",
            10,
            AlertUnit.PERCENT,
            HOUR_MINUTES,
            "delivery-failures.md",
            volume_floor=20,
        ),
        _rule(
            PlatformAlertCode.DOCUMENT_EXTRACTION_UNAVAILABLE,
            IncidentSeverity.SEV2,
            "Document extraction is unavailable.",
            0,
            AlertUnit.COUNT,
            SIGNAL_WINDOW_MINUTES,
            "llm-outage.md",
        ),
        _rule(
            PlatformAlertCode.LLM_ERRORS,
            IncidentSeverity.SEV1,
            "Language model calls fail.",
            5,
            AlertUnit.PERCENT,
            SIGNAL_WINDOW_MINUTES,
            "llm-outage.md",
            volume_floor=20,
        ),
        _rule(
            PlatformAlertCode.HANDOFF_SPIKE,
            IncidentSeverity.SEV2,
            "Far more conversations go to people than in an hour of the last week.",
            3,
            AlertUnit.RATIO,
            HOUR_MINUTES,
            "assistant-quality.md",
            volume_floor=5,
        ),
        _rule(
            PlatformAlertCode.TOOL_ERRORS,
            IncidentSeverity.SEV3,
            "The assistant's tools (bookings, prices, availability) fail.",
            5,
            AlertUnit.COUNT,
            HOUR_MINUTES,
            "assistant-quality.md",
        ),
        _rule(
            PlatformAlertCode.STALE_WORKER,
            IncidentSeverity.SEV2,
            "A worker of the current release stopped writing its pulse.",
            0,
            AlertUnit.COUNT,
            # Pulses are kept a day: a hung worker pages until it is replaced.
            AlertWindowMinutes(24 * 60),
            "stuck-worker.md",
        ),
        _rule(
            PlatformAlertCode.OTP_CAP_TRIPS,
            IncidentSeverity.SEV2,
            "A platform cap refused login codes (SMS pumping or a login flood).",
            0,
            AlertUnit.COUNT,
            SIGNAL_WINDOW_MINUTES,
            "sms-pumping.md",
        ),
        _rule(
            PlatformAlertCode.QUALITY_DROP,
            IncidentSeverity.SEV3,
            "The judge's scores of real conversations fell against the week before.",
            QUALITY_DROP_PERCENT,
            AlertUnit.PERCENT,
            DAY_MINUTES,
            "assistant-quality.md",
            volume_floor=QUALITY_DROP_FLOOR,
        ),
        _rule(
            PlatformAlertCode.SPEND_SPIKE,
            IncidentSeverity.SEV2,
            "Today's provider spend is far above the daily mean of the week before.",
            3,
            AlertUnit.RATIO,
            DAY_MINUTES,
            "spend-spike.md",
            volume_floor=5,
        ),
        _rule(
            PlatformAlertCode.SPEND_BUDGET,
            IncidentSeverity.SEV2,
            "Today's provider spend passed 80% of the platform's daily budget.",
            80,
            AlertUnit.PERCENT,
            DAY_MINUTES,
            "spend-spike.md",
        ),
        _rule(
            PlatformAlertCode.BACKFILL_STALLED,
            IncidentSeverity.SEV3,
            "A post-deploy data task is not done a day after it became due.",
            0,
            AlertUnit.COUNT,
            DAY_MINUTES,
            "stalled-data-task.md",
        ),
        _rule(
            PlatformAlertCode.WORKER_DOWN,
            IncidentSeverity.SEV1,
            "No background worker wrote its pulse for five minutes; customers "
            "get no answers.",
            300,
            AlertUnit.SECONDS,
            CHECK_INTERVAL_MINUTES,
            "worker-down.md",
        ),
        _rule(
            PlatformAlertCode.VOICE_HEALTH,
            IncidentSeverity.SEV2,
            "The phone assistant's voice platform fails its API calls, or its "
            "finished calls stopped while the week before expects them.",
            2,
            AlertUnit.COUNT,
            SIGNAL_WINDOW_MINUTES,
            "voice-outage.md",
            volume_floor=3,
        ),
        _rule(
            PlatformAlertCode.SPEND_BUDGET_STOP,
            IncidentSeverity.SEV1,
            "Today's provider spend reached the daily budget stop; every "
            "assistant hands customers to the team until UTC midnight.",
            100,
            AlertUnit.PERCENT,
            DAY_MINUTES,
            "platform-brakes.md",
        ),
        _rule(
            PlatformAlertCode.MISSED_JOB_RUNS,
            IncidentSeverity.SEV2,
            "A periodic job did not succeed within its interval and grace.",
            0,
            AlertUnit.COUNT,
            CHECK_INTERVAL_MINUTES,
            "missed-job-runs.md",
        ),
        _rule(
            PlatformAlertCode.PAYMENT_MISMATCH,
            IncidentSeverity.SEV2,
            "The daily reconciliation found payments whose status at Flitt or "
            "Stripe differs from the platform's record.",
            0,
            AlertUnit.COUNT,
            DAY_MINUTES,
            "payment-mismatch.md",
        ),
        *BURN_RATE_RULES,  # The SLOs' multi-window burn rates (1163).
        *AUDIT_ALERT_RULES,  # The audit log's anomalies and chains (1193).
        *PLATFORM_HEALTH_ALERT_RULES,  # Storage, latency, backups, SMS (LOG-04/05).
        *ABUSE_ALERT_RULES,  # Booking spikes, WhatsApp quality (ABUSE-04, VOICE-09).
    )
}
