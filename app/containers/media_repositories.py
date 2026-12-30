from dependency_injector import containers
from dependency_injector.providers import DependenciesContainer, Singleton

from app.containers.adapters.media_collections_container import (
    MediaCollectionsContainer,
)
from app.repositories.accounting_book_repository import AccountingBookRepository
from app.repositories.accounting_document_repository import AccountingDocumentRepository
from app.repositories.message_media_repository import MessageMediaRepository
from app.repositories.widget_upload_repository import WidgetUploadRepository


class MediaRepositoriesContainer(containers.DeclarativeContainer):
    """
    The repositories of the files customers send (migration 1081) and of
    the files website chat visitors upload before their message (1191).
    `RepositoriesContainer` extends it, so it is read as
    `repositories.message_media_repo` and `repositories.widget_upload_repo`
    like every other repository.
    """

    media_collections: MediaCollectionsContainer = DependenciesContainer()  # type: ignore[assignment]

    message_media_repo: Singleton[MessageMediaRepository] = Singleton(
        MessageMediaRepository,
        collection=media_collections.message_media_collection,
    )
    accounting_document_repo: Singleton[AccountingDocumentRepository] = Singleton(
        AccountingDocumentRepository,
        collection=media_collections.accounting_documents_collection,
        settings_collection=media_collections.accounting_settings_collection,
    )
    accounting_book_repo: Singleton[AccountingBookRepository] = Singleton(
        AccountingBookRepository,
        collection=media_collections.accounting_books_collection,
    )
    widget_upload_repo: Singleton[WidgetUploadRepository] = Singleton(
        WidgetUploadRepository,
        collection=media_collections.widget_upload_collection,
    )
