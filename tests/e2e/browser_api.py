"""The browser suite's API uses the published FX fixtures even when the worker runs."""

from fastapi import FastAPI

from app.containers.app import AppContainer
from app.contracts.first_answer_call import FirstAnswerCallerContract
from app.main import create_application
from app.schemas.dto.setup.first_answer_call import OwnerVoicePreview
from app.schemas.typings.voice.booleans import IsPreviewCallAvailable
from scripts.visual_api import create_visual_application, replace_provider
from tests.billing.rate_feed_fakes import fixture_rate_clients


def use_fixture_rates(container: AppContainer) -> AppContainer:
    nbg, ecb = fixture_rate_clients()
    replace_provider(container.clients.nbg_rates_client, nbg)
    replace_provider(container.clients.ecb_rates_client, ecb)
    return container


class BrowserPreviewLine(FirstAnswerCallerContract):
    """Accept onboarding calls at the carrier edge, without dialing a phone."""

    def is_available(self) -> IsPreviewCallAvailable:
        return True

    def request_call(self, preview: OwnerVoicePreview) -> None:
        del preview


def use_browser_fixtures(container: AppContainer) -> AppContainer:
    replace_provider(container.adapters.first_answer_caller, BrowserPreviewLine())
    return use_fixture_rates(container)


def create_browser_application() -> FastAPI:
    return create_application(prepare=use_browser_fixtures)


def create_visual_browser_application() -> FastAPI:
    return create_visual_application(prepare=use_browser_fixtures)
