"""The December 2026 launch generation, also used to migrate earlier subscriptions.

Snapshot generations are immutable. A later catalogue can select a new generation
without changing how a historical subscription was upgraded.
"""

from typing import NamedTuple

from app.schemas.constants.billing import PlanKey


class LaunchBook(NamedTuple):
    monthly: tuple[int, int, int]
    additional: tuple[int, int, int]
    setup: int
    overage_minor: int


PLAN_ORDER = (PlanKey.CHAT, PlanKey.VOICE_AND_CHAT, PlanKey.PLUS)
LAUNCH_VOLUMES = {
    PlanKey.CHAT: (780, 1_000),
    PlanKey.VOICE_AND_CHAT: (2_600, 2_500),
    PlanKey.PLUS: (9_000, 5_000),
}
# Monthly, additional and setup in whole units. Overage in minor units.
LAUNCH_BOOKS = {
    "USD": LaunchBook((159, 399, 1249), (149, 369, 1149), 69, 35),
    "EUR": LaunchBook((149, 369, 1149), (139, 339, 1059), 65, 35),
    "GEL": LaunchBook((429, 1069, 3349), (399, 989, 3079), 185, 95),
    "AMD": LaunchBook((61900, 154900, 484900), (57900, 142900, 445900), 26900, 13500),
    "ILS": LaunchBook((579, 1449, 4549), (539, 1349, 4179), 249, 125),
    "KZT": LaunchBook((79900, 199900, 624900), (74900, 184900, 574900), 34900, 17500),
    "PLN": LaunchBook((619, 1549, 4849), (579, 1429, 4459), 269, 135),
}
