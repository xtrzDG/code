"""
Plan quotes per country: the local price books, euros, dated estimates, no made-up rate.
"""

import pytest

from app.contracts.catalog_registries import ExchangeRateRegistryContract
from app.registries.billing.plan_registry import PlanRegistry
from app.schemas.constants.billing import PlanKey
from app.schemas.dto.catalog.plan_quotes import (
    PlanQuote,
    PlanQuoteRequest,
)
from app.schemas.exceptions.application_errors import (
    UnknownCountryError,
    UnsupportedLanguageError,
)
from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    LanguageTag,
)
from app.use_cases.catalog.quote_plans_use_case import QuotePlansUseCase
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from tests.billing.billing_registries import static_rate_registry
from tests.billing.exchange_rate_fixtures import rate_registry
from tests.localization.builders import get_country_registry


def build_quote_plans_use_case(
    exchange_rate_registry: ExchangeRateRegistryContract | None = None,
) -> QuotePlansUseCase:
    return QuotePlansUseCase(
        plan_registry=PlanRegistry(),
        country_registry=get_country_registry(),
        exchange_rate_registry=(
            exchange_rate_registry
            if exchange_rate_registry is not None
            else rate_registry()
        ),
        localized_text_resolver=LocalizedTextResolver(),
    )


def find_quote(quotes: list[PlanQuote], plan_key: PlanKey) -> PlanQuote:
    return next(quote for quote in quotes if quote.plan_key is plan_key)


def test_georgian_quotes_come_from_the_lari_price_book() -> None:
    quote_list = build_quote_plans_use_case().run(
        PlanQuoteRequest(
            country_code=CountryCode("GE"), display_language=LanguageTag("ka")
        )
    )
    voice = find_quote(quote_list.quotes, PlanKey.VOICE_AND_CHAT)

    assert quote_list.local_currency_code == "GEL"
    # Georgian is not a cabinet language: the names read English, the money
    # still formats for the ka locale.
    assert voice.name == "Voice + chat"
    assert voice.monthly_price.money.amount_minor == 17500
    assert voice.monthly_price.text == "175,00\xa0€"
    assert voice.local_monthly_price is not None
    assert voice.local_monthly_price.money.amount_minor == 51700
    assert voice.local_monthly_price.text == "517,00\xa0₾"
    assert voice.local_monthly_price.is_estimated is False
    assert voice.local_setup_fee is not None
    assert voice.local_setup_fee.money.amount_minor == 44300
    assert voice.local_setup_fee.is_estimated is False
    assert voice.annual_price.money.amount_minor == 178500
    assert voice.local_annual_price is not None
    assert voice.local_annual_price.money.amount_minor == 527340
    assert voice.local_annual_price.is_estimated is False
    # The concept gives the overage only as "≈ 0.44 GEL": a conversion.
    assert voice.local_overage_price_per_minute is not None
    assert voice.local_overage_price_per_minute.money.amount_minor == 44
    assert voice.local_overage_price_per_minute.is_estimated is True
    assert quote_list.exchange_rate is not None
    assert quote_list.exchange_rate.rate == 2.9552
    chat = find_quote(quote_list.quotes, PlanKey.CHAT)
    plus = find_quote(quote_list.quotes, PlanKey.PLUS)
    assert chat.local_monthly_price is not None
    assert chat.local_monthly_price.money.amount_minor == 29300
    assert plus.local_monthly_price is not None
    assert plus.local_monthly_price.money.amount_minor == 103100


@pytest.mark.parametrize(
    ("language", "expected_name", "expected_monthly_text"),
    [
        ("it", "Voce + chat", "175,00\xa0€"),
        ("en", "Voice + chat", "€175.00"),
        ("es", "Voz + chat", "175,00\xa0€"),
        ("ru", "Голос + чат", "175,00\xa0€"),
        ("fr", "Voix + chat", "175,00\xa0€"),
        # A language the cabinet lacks: English names, money in its locale.
        ("de", "Voice + chat", "175,00\xa0€"),
    ],
)
def test_quotes_are_rendered_in_the_display_language(
    language: str,
    expected_name: str,
    expected_monthly_text: str,
) -> None:
    quote_list = build_quote_plans_use_case().run(
        PlanQuoteRequest(
            country_code=CountryCode("GE"), display_language=LanguageTag(language)
        )
    )
    voice = find_quote(quote_list.quotes, PlanKey.VOICE_AND_CHAT)

    assert voice.name == expected_name
    assert voice.monthly_price.text == expected_monthly_text


def test_the_plan_catalog_renders_in_italian() -> None:
    quote_list = build_quote_plans_use_case().run(
        PlanQuoteRequest(
            country_code=CountryCode("IT"), display_language=LanguageTag("it")
        )
    )

    assert [str(quote.name) for quote in quote_list.quotes] == [
        "Chat",
        "Voce + chat",
        "Plus",
    ]
    for quote in quote_list.quotes:
        assert "al mese" in str(quote.description)
        assert "a month" not in str(quote.description)


def test_without_a_rate_quotes_never_invent_a_local_price() -> None:
    quote_list = build_quote_plans_use_case(
        static_rate_registry([("EUR", "GEL", "2.9552")])
    ).run(
        PlanQuoteRequest(
            country_code=CountryCode("JP"), display_language=LanguageTag("en")
        )
    )

    assert quote_list.local_currency_code == "JPY"
    assert quote_list.exchange_rate is None
    for quote in quote_list.quotes:
        assert quote.monthly_price.money.currency_code == "EUR"
        assert quote.local_monthly_price is None
        assert quote.local_annual_price is None
        assert quote.local_setup_fee is None
        assert quote.local_overage_price_per_minute is None


def test_usa_quotes_dollars_from_the_price_book_whatever_the_rate() -> None:
    quote_list = build_quote_plans_use_case(
        rate_registry([("EUR", "USD", "1.1351")])
    ).run(
        PlanQuoteRequest(
            country_code=CountryCode("US"), display_language=LanguageTag("en")
        )
    )
    plus = find_quote(quote_list.quotes, PlanKey.PLUS)

    assert plus.local_monthly_price is not None
    assert plus.local_monthly_price.is_estimated is False
    assert plus.local_monthly_price.money.amount_minor == 38900
    assert plus.local_monthly_price.money.currency_code == "USD"
    assert plus.local_setup_fee is not None
    assert plus.local_setup_fee.money.amount_minor == 16900
    assert plus.local_setup_fee.is_estimated is False
    # Only the per-minute overage, which no book prices, is an estimate.
    assert plus.local_overage_price_per_minute is not None
    assert plus.local_overage_price_per_minute.is_estimated is True
    rate = quote_list.exchange_rate
    assert rate is not None
    assert (str(rate.rate_value), str(rate.source)) == (
        "1.1351",
        "European Central Bank",
    )


def test_euro_countries_get_the_euro_price_as_local() -> None:
    quote_list = build_quote_plans_use_case().run(
        PlanQuoteRequest(
            country_code=CountryCode("LT"), display_language=LanguageTag("lt")
        )
    )
    plus = find_quote(quote_list.quotes, PlanKey.PLUS)

    assert quote_list.exchange_rate is None
    assert plus.local_monthly_price is not None
    assert plus.local_monthly_price.money == plus.monthly_price.money
    assert plus.local_monthly_price.is_estimated is False
    assert plus.local_overage_price_per_minute is not None
    assert plus.local_overage_price_per_minute.money.amount_minor == 15


def test_a_known_rate_gives_estimated_local_prices() -> None:
    quote_list = build_quote_plans_use_case(
        rate_registry([("EUR", "TRY", "38")], today="2026-09-30")
    ).run(
        PlanQuoteRequest(
            country_code=CountryCode("TR"), display_language=LanguageTag("tr")
        )
    )
    chat = find_quote(quote_list.quotes, PlanKey.CHAT)

    rate = quote_list.exchange_rate
    assert rate is not None
    assert (str(rate.rate_value), str(rate.rate_date), rate.is_derived) == (
        "38",
        "2026-09-30",
        False,
    )
    assert chat.local_monthly_price is not None
    assert chat.local_monthly_price.money.amount_minor == 376200
    assert chat.local_monthly_price.money.currency_code == "TRY"
    assert chat.local_monthly_price.is_estimated is True
    assert chat.local_annual_price is not None
    assert chat.local_annual_price.is_estimated is True
    assert chat.local_setup_fee is not None
    assert chat.local_setup_fee.is_estimated is True


@pytest.mark.parametrize(
    ("country", "currency", "monthly_minor", "setup_minor"),
    [
        ("AM", "AMD", 4290000, 6490000),
        ("IL", "ILS", 39900, 59900),
        ("KZ", "KZT", 5590000, 8390000),
        ("PL", "PLN", 42900, 64900),
    ],
)
def test_regional_price_books_are_quoted_as_billed(
    country: str, currency: str, monthly_minor: int, setup_minor: int
) -> None:
    quote_list = build_quote_plans_use_case(
        rate_registry([("EUR", currency, "400")], today="2026-09-30")
    ).run(
        PlanQuoteRequest(
            country_code=CountryCode(country), display_language=LanguageTag("en")
        )
    )
    chat = find_quote(quote_list.quotes, PlanKey.CHAT)

    assert chat.local_monthly_price is not None
    assert chat.local_monthly_price.is_estimated is False
    assert chat.local_monthly_price.money.currency_code == currency
    assert chat.local_monthly_price.money.amount_minor == monthly_minor
    assert chat.local_setup_fee is not None
    assert chat.local_setup_fee.money.amount_minor == setup_minor


def test_quotes_reject_unknown_countries_and_languages() -> None:
    use_case = build_quote_plans_use_case()

    with pytest.raises(UnknownCountryError):
        use_case.run(
            PlanQuoteRequest(
                country_code=CountryCode("ZZ"), display_language=LanguageTag("en")
            )
        )
    with pytest.raises(UnsupportedLanguageError):
        use_case.run(
            PlanQuoteRequest(
                country_code=CountryCode("GE"), display_language=LanguageTag("xx")
            )
        )
