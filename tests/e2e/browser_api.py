"""The browser suite's API uses the published FX fixtures even when the worker runs."""

import os

from fastapi import FastAPI

from app.adapters.documents.accounting_vault import AccountingVault
from app.adapters.exports.encrypted_object_export_archive_storage_adapter import (
    EncryptedObjectExportArchiveStorageAdapter,
)
from app.containers.app import AppContainer
from app.main import create_application
from app.schemas.typings.platform.strings import PlatformSecret
from scripts.visual_api import create_visual_application, replace_provider
from tests.accounting.browser_reader import BrowserDocumentReader
from tests.accounting.fixtures import enable_documents
from tests.billing.rate_feed_fakes import fixture_rate_clients
from tests.security.previous_key_fakes import DictObjectStorage


def use_fixture_rates(container: AppContainer) -> AppContainer:
    nbg, ecb = fixture_rate_clients()
    replace_provider(container.clients.nbg_rates_client, nbg)
    replace_provider(container.clients.ecb_rates_client, ecb)
    # The browser backend owns this ephemeral store. No bucket or model credentials.
    vault = AccountingVault(
        EncryptedObjectExportArchiveStorageAdapter(
            DictObjectStorage(), PlatformSecret("offline-browser-document-storage")
        )
    )
    replace_provider(container.adapters.accounting_vault, vault)
    replace_provider(container.use_cases.accounting_extractor, BrowserDocumentReader())
    if os.environ.get("E2E_VISUAL_DOCUMENTS") == "1":
        enable_documents(container)
    return container


def create_browser_application() -> FastAPI:
    return create_application(prepare=use_fixture_rates)


def create_visual_browser_application() -> FastAPI:
    return create_visual_application(prepare=use_fixture_rates)
