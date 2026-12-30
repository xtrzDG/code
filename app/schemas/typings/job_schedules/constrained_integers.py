"""Keep abc order."""

from base_typed_int import BaseConstrainedTypedInt


class JobStartHour(BaseConstrainedTypedInt):
    """The local hour (0-23) from which a daily job is due each day."""

    ge = 0
    le = 23
