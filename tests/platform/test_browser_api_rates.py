"""The browser suite can refresh both exchange rates without a network."""

from unittest.mock import patch

from app.clients.http.safe_http_fetcher import SafeHttpFetcher
from app.containers.app import AppContainer
from app.schemas.typings.billing.constrained_strings import ExchangeRateDate
from tests.e2e.browser_api import use_fixture_rates


def test_browser_api_reads_both_published_rate_fixtures() -> None:
    with patch.object(SafeHttpFetcher, "fetch", side_effect=AssertionError):
        container = use_fixture_rates(AppContainer())
        lari = container.clients.nbg_rates_client().fetch_latest()
        euro = container.clients.ecb_rates_client().fetch_latest()

    assert lari.rate_date == ExchangeRateDate("2026-10-03")
    assert euro.rate_date == ExchangeRateDate("2026-10-02")
