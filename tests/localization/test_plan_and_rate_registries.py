from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.contracts.registries import PlanRegistryContract
from app.registries.billing.plan_registry import PlanRegistry
from app.schemas.constants.billing import PlanKey
from app.schemas.constants.channels import ChannelKind
from app.schemas.dto.billing import Money
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import (
    CurrencyCode,
    LanguageTag,
)
from tests.billing.exchange_rate_fixtures import rate_registry

PLANS: PlanRegistryContract = PlanRegistry()
RATES: ExchangeRateRegistryContract = rate_registry()


def money(amount_minor: int, currency_code: str) -> Money:
    return Money(
        amount_minor=MoneyAmountMinor(amount_minor),
        currency_code=CurrencyCode(currency_code),
    )


def test_plans_follow_the_concept() -> None:
    chat = PLANS.get(PlanKey.CHAT)
    voice = PLANS.get(PlanKey.VOICE_AND_CHAT)
    plus = PLANS.get(PlanKey.PLUS)

    assert (chat.monthly_price, voice.monthly_price, plus.monthly_price) == (
        money(14900, "EUR"),
        money(36900, "EUR"),
        money(114900, "EUR"),
    )
    assert (chat.included_voice_minutes, chat.included_dialogs) == (780, 1000)
    assert (voice.included_voice_minutes, voice.included_dialogs) == (2600, 2500)
    assert (plus.included_voice_minutes, plus.included_dialogs) == (9000, 5000)
    for plan in (chat, voice, plus):
        assert plan.setup_fee == money(6500, "EUR")
        assert plan.overage_price_per_minute == money(35, "EUR")
        assert plan.annual_discount_percent == 15
        assert plan.trial_days == 14
        assert plan.grace_period_days == 7
        for language in ("en", "es", "ru", "fr", "it"):
            assert LanguageTag(language) in plan.names.values
            description = str(plan.descriptions.values[LanguageTag(language)])
            assert str(int(plan.included_voice_minutes)) in description
            assert str(int(plan.included_dialogs)) in description


def test_all_plans_include_every_live_channel() -> None:
    chat = PLANS.get(PlanKey.CHAT)
    voice = PLANS.get(PlanKey.VOICE_AND_CHAT)

    assert chat.channels == voice.channels == PLANS.get(PlanKey.PLUS).channels
    assert all(plan.is_voice_included for plan in PLANS.list_all())
    assert set(chat.channels) == {
        ChannelKind.PHONE,
        ChannelKind.WHATSAPP,
        ChannelKind.INSTAGRAM,
        ChannelKind.MESSENGER,
        ChannelKind.TELEGRAM,
        ChannelKind.WEB_CHAT,
    }


def test_list_all_is_in_plan_order() -> None:
    assert [plan.key for plan in PLANS.list_all()] == [
        PlanKey.CHAT,
        PlanKey.VOICE_AND_CHAT,
        PlanKey.PLUS,
    ]


def test_price_books_have_explicit_prices_and_no_invented_currencies() -> None:
    gel = CurrencyCode("GEL")

    assert PLANS.find_local_monthly_price(PlanKey.CHAT, gel) == money(42900, "GEL")
    assert PLANS.find_local_monthly_price(PlanKey.VOICE_AND_CHAT, gel) == money(
        106900, "GEL"
    )
    assert PLANS.find_local_monthly_price(PlanKey.PLUS, gel) == money(334900, "GEL")
    assert PLANS.find_local_setup_fee(PlanKey.PLUS, gel) == money(18500, "GEL")
    assert PLANS.find_local_monthly_price(PlanKey.PLUS, CurrencyCode("EUR")) == money(
        114900, "EUR"
    )
    assert PLANS.find_local_monthly_price(PlanKey.CHAT, CurrencyCode("USD")) == money(
        15900, "USD"
    )
    assert PLANS.find_local_setup_fee(PlanKey.CHAT, CurrencyCode("AMD")) == money(
        2690000, "AMD"
    )
    assert PLANS.find_local_monthly_price(PlanKey.CHAT, CurrencyCode("JPY")) is None
    assert PLANS.find_local_setup_fee(PlanKey.CHAT, CurrencyCode("GBP")) is None


def test_returned_plans_are_copies() -> None:
    plan = PLANS.get(PlanKey.CHAT)
    plan.channels.remove(ChannelKind.PHONE)

    assert ChannelKind.PHONE in PLANS.get(PlanKey.CHAT).channels


def test_the_catalog_rates_are_dated_and_named() -> None:
    eur_to_gel = RATES.find_rate(CurrencyCode("EUR"), CurrencyCode("GEL"))

    assert eur_to_gel is not None
    assert eur_to_gel.rate == 2.9552
    assert str(eur_to_gel.rate_value) == "2.9552"
    assert eur_to_gel.rate_date == "2026-09-30"
    assert eur_to_gel.source == "National Bank of Georgia"
    assert eur_to_gel.is_derived is False
    gel_to_eur = RATES.find_rate(CurrencyCode("GEL"), CurrencyCode("EUR"))
    assert gel_to_eur is not None
    assert gel_to_eur.is_derived is True
    assert RATES.find_rate(CurrencyCode("EUR"), CurrencyCode("AMD")) is None
