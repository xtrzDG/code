from base_typed_int import BaseConstrainedTypedInt


class BookAmount(BaseConstrainedTypedInt):
    """Positive cash movement in minor units, safe to sum in a browser."""

    ge = 1
    le = 999_999_999_999


class BookBalanceMinor(BaseConstrainedTypedInt):
    ge = -999_999_999_999_999
    le = 999_999_999_999_999


class BookRevision(BaseConstrainedTypedInt):
    ge = 0


class BookSum(BaseConstrainedTypedInt):
    """Exact integer up to the interoperable JSON boundary."""

    ge = -9_007_199_254_740_991
    le = 9_007_199_254_740_991
