"""
When the founder's daily outreach summary goes out and what it covers:
every day from 08:00 in New York (17:00 in Tbilisi), the 24 hours up to
that day's 08:00 (23 or 25 on the days the clocks change).
"""

from datetime import timedelta

from typed_time_provider import Microseconds

from app.schemas.dto.jobs import DailyJobStart
from app.schemas.typings.job_schedules.constrained_integers import JobStartHour
from app.schemas.typings.localization.constrained_strings import TimezoneName
from app.schemas.typings.storage.constrained_integers import DocumentQueryLimit
from app.utilities.jobs.periodic_runs import daily_start_day, daily_start_moment

OUTREACH_SUMMARY_START: DailyJobStart = DailyJobStart(
    time_zone=TimezoneName("America/New_York"), hour=JobStartHour(8)
)
# The most sign-ups and payments one summary lists (the page has the rest).
SUMMARY_ROW_LIMIT: DocumentQueryLimit = DocumentQueryLimit(200)


def summary_window(now: Microseconds) -> tuple[Microseconds, Microseconds]:
    """
    (start, end) of the summary due at `now`: from the previous day's
    08:00 in New York up to the 08:00 that last passed.
    """

    day = daily_start_day(OUTREACH_SUMMARY_START, now)
    return (
        daily_start_moment(OUTREACH_SUMMARY_START, day - timedelta(days=1)),
        daily_start_moment(OUTREACH_SUMMARY_START, day),
    )
