from dependency_injector import containers
from dependency_injector.providers import DependenciesContainer

from app.containers.adapters.document_collection_provider import document_collection
from app.containers.clients import ClientsContainer
from app.containers.config import ConfigContainer
from app.containers.time_provider import TimeProviderContainer
from app.containers.utilities import UtilitiesContainer
from app.schemas.domain.accounting_books import AccountingBookDocument
from app.schemas.domain.accounting_documents import AccountingDocument
from app.schemas.domain.accounting_settings import AccountingSettingsDocument
from app.schemas.domain.message_media import MessageMediaDocument
from app.schemas.domain.widget_uploads import WidgetUploadDocument


class MediaCollectionsContainer(containers.DeclarativeContainer):
    """
    The document collections of the files customers send (migration 1081):
    one row per stored voice note or photo, and one per file a website chat
    visitor uploaded before their message (1191). A sibling of
    DocumentCollectionsContainer with the same storage factory (Postgres
    with DATABASE_URL, else in memory).
    """

    clients: ClientsContainer = DependenciesContainer()  # type: ignore[assignment]
    config: ConfigContainer = DependenciesContainer()  # type: ignore[assignment]
    time_provider: TimeProviderContainer = DependenciesContainer()  # type: ignore[assignment]
    utilities: UtilitiesContainer = DependenciesContainer()  # type: ignore[assignment]

    accounting_books_collection = document_collection(
        AccountingBookDocument,
        "accounting_books",
        config,
        clients,
        utilities,
        time_provider,
    )
    accounting_settings_collection = document_collection(
        AccountingSettingsDocument,
        "accounting_settings",
        config,
        clients,
        utilities,
        time_provider,
    )
    accounting_documents_collection = document_collection(
        AccountingDocument,
        "accounting_documents",
        config,
        clients,
        utilities,
        time_provider,
    )
    message_media_collection = document_collection(
        MessageMediaDocument,
        "message_media",
        config,
        clients,
        utilities,
        time_provider,
    )
    widget_upload_collection = document_collection(
        WidgetUploadDocument,
        "widget_uploads",
        config,
        clients,
        utilities,
        time_provider,
    )
