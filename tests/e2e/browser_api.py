"""The browser suite's API uses the published FX fixtures even when the worker runs."""

from fastapi import FastAPI

from app.containers.app import AppContainer
from app.main import create_application
from scripts.visual_api import create_visual_application, replace_provider
from tests.billing.rate_feed_fakes import fixture_rate_clients


def use_fixture_rates(container: AppContainer) -> AppContainer:
    nbg, ecb = fixture_rate_clients()
    replace_provider(container.clients.nbg_rates_client, nbg)
    replace_provider(container.clients.ecb_rates_client, ecb)
    return container


def create_browser_application() -> FastAPI:
    return create_application(prepare=use_fixture_rates)


def create_visual_browser_application() -> FastAPI:
    return create_visual_application(prepare=use_fixture_rates)
