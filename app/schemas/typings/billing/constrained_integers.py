"""Keep abc order."""

from base_typed_int import BaseConstrainedTypedInt


class BillingCreditAmountMinor(BaseConstrainedTypedInt):
    """
    Credit of one ledger line in minor units of its currency: at least one
    minor unit and at most 100 000.00 (a grant is a goodwill gesture, never
    a fortune).

    Example:
        two_months_free = BillingCreditAmountMinor(103400)  # 1 034.00 GEL
    """

    ge = 1
    le = 10_000_000


class BillingIntervalMonths(BaseConstrainedTypedInt):
    """
    Months between two automatic charges of a subscription (1 or 12).

    Example:
        annual_interval = BillingIntervalMonths(12)
    """

    ge = 1
    le = 12


class ClientDiscountPercent(BaseConstrainedTypedInt):
    """
    Whole-number discount a platform admin gave one client on its service
    periods (1 to 100; 100 is a free period).

    Example:
        launch_deal = ClientDiscountPercent(30)
    """

    ge = 1
    le = 100


class CostMicroUsd(BaseConstrainedTypedInt):
    """
    Provider cost in millionths of a US dollar (no floating point money).

    Example:
        voice_minute_cost = CostMicroUsd(80_000)  # $0.08
    """

    ge = 0


class CurrencyMinorUnitDigits(BaseConstrainedTypedInt):
    """Number of minor-unit digits of a currency (EUR 2, JPY 0, KWD 3)."""

    ge = 0
    le = 4


class DiscountPercent(BaseConstrainedTypedInt):
    """Whole-number discount, e.g. 15 for the annual plan discount."""

    ge = 0
    le = 100


class DunningRecipientCount(BaseConstrainedTypedInt):
    """
    How many owner addresses (e-mails, Telegram chats) a notice about a
    retried charge was queued for.

    Example:
        reached = DunningRecipientCount(2)
    """

    ge = 0


class ExchangeRateDayNumber(BaseConstrainedTypedInt):
    """
    The calendar day a rate was set for as the number YYYYMMDD, so the
    newest rate of a pair is found by an index.

    Example:
        nbg_rate_day = ExchangeRateDayNumber(20260930)
    """

    ge = 19700101
    le = 99991231


class GracePeriodDays(BaseConstrainedTypedInt):
    """Days a failed payment is tolerated before leads-only mode (concept: 7)."""

    ge = 0
    le = 90


class IncludedDialogs(BaseConstrainedTypedInt):
    """Text dialogs included in a plan package per month."""

    ge = 0


class IncludedVoiceMinutes(BaseConstrainedTypedInt):
    """Voice minutes included in a plan package per month."""

    ge = 0


class MoneyAmountMinor(BaseConstrainedTypedInt):
    """
    Non-negative money amount in minor units of its currency (cents, tetri).

    Example:
        voice_plan_price = MoneyAmountMinor(51700)  # 517.00 GEL
    """

    ge = 0


class OverageVoiceMinutes(BaseConstrainedTypedInt):
    """Voice minutes used above the package of a plan in one period."""

    ge = 0


class PaymentCardExpiryMonth(BaseConstrainedTypedInt):
    """
    Month (1 to 12) a saved card expires in, as the payment provider names it.

    Example:
        expires_in = PaymentCardExpiryMonth(9)
    """

    ge = 1
    le = 12


class PaymentCardExpiryYear(BaseConstrainedTypedInt):
    """
    Four-digit year a saved card expires in.

    Example:
        expires_in = PaymentCardExpiryYear(2029)
    """

    ge = 2000
    le = 2199


class PaymentRetryAttempt(BaseConstrainedTypedInt):
    """
    Which retry of a declined automatic charge this is (1 to 3): the
    platform charges the saved card again on days 1, 3 and 6 of the grace
    period.

    Example:
        last_try = PaymentRetryAttempt(3)
    """

    ge = 1
    le = 3


class PaymentRetryDayOffset(BaseConstrainedTypedInt):
    """
    Day of the grace period a retry of a declined charge is due on, counted
    from the decline (day 1 is the next day).

    Example:
        second_retry_day = PaymentRetryDayOffset(3)
    """

    ge = 1
    le = 30


class ReconciledOrderCount(BaseConstrainedTypedInt):
    """
    Payment orders one daily reconciliation compared with their payment
    provider, or could not compare (the provider did not answer).
    """

    ge = 0


class TrialCardPromptDayOffset(BaseConstrainedTypedInt):
    """
    Whole local days after a trial starts from which the cabinet asks the
    owner to save a card for the first charge (9: from day 10).

    Example:
        prompt_from = TrialCardPromptDayOffset(9)
    """

    ge = 1
    le = 60


class CardChargeWaitHours(BaseConstrainedTypedInt):
    """
    Hours the end of a trial with a saved card waits for the card's first
    automatic charge before it is billed like a trial without a card.

    Example:
        wait = CardChargeWaitHours(24)
    """

    ge = 1
    le = 72


class PackageUsagePercent(BaseConstrainedTypedInt):
    """
    Whole percent of an included package used in one period (may exceed 100).

    Example:
        minutes_share = PackageUsagePercent(82)
    """

    ge = 0


class QuoteFactor(BaseConstrainedTypedInt):
    """A positive fixed-point coefficient used for a quote."""

    ge = 1


class TrialDays(BaseConstrainedTypedInt):
    """Length of the free trial (concept: 14 days)."""

    ge = 0
    le = 90


class TrialExtensionDays(BaseConstrainedTypedInt):
    """
    Days a platform admin adds to a client's free trial at once (a slow
    onboarding gets a week or two more).

    Example:
        one_more_week = TrialExtensionDays(7)
    """

    ge = 1
    le = 60


class UsageQuantity(BaseConstrainedTypedInt):
    """Quantity of one usage event in the unit of its UsageKind."""

    ge = 0


class UsageQuantityTotal(BaseConstrainedTypedInt):
    """Sum of the quantities of one UsageKind over a period."""

    ge = 0


class UsedDialogs(BaseConstrainedTypedInt):
    """Text dialogs started in one billing period."""

    ge = 0


class UsedVoiceMinutes(BaseConstrainedTypedInt):
    """Voice minutes used in one billing period, rounded up to whole minutes."""

    ge = 0


# Keep abc order for all non example types, if possible.
