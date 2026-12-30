from collections.abc import Iterable
from io import BytesIO
from pathlib import Path

from app.adapters.documents.local_document_objects import LocalDocumentObjects
from app.adapters.exports.encrypted_object_export_archive_storage_adapter import (
    EncryptedObjectExportArchiveStorageAdapter,
)
from app.contracts.accounting import AccountingVaultContract
from app.contracts.export_archives import ExportArchiveStorageContract
from app.contracts.object_storage import ObjectStorageClientContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.environment import DeploymentEnvironment
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.privacy.strings import ExportArchivePath


class AccountingVault(AccountingVaultContract):
    """Original bytes sealed with the existing per-business file envelope."""

    def __init__(self, storage: ExportArchiveStorageContract | None) -> None:
        self._storage = storage

    def storage(self) -> ExportArchiveStorageContract:
        if self._storage is None:
            raise ExternalServiceError("Encrypted document storage is unavailable.")
        return self._storage

    def put(
        self, business_id: BusinessId, document_id: AccountingDocumentId, content: bytes
    ) -> None:
        self.storage().store(
            business_id, original_path(business_id, document_id), BytesIO(content)
        )

    def read(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> Iterable[bytes] | None:
        return self.storage().stream(
            business_id, original_path(business_id, document_id)
        )

    def delete(
        self, business_id: BusinessId, document_id: AccountingDocumentId
    ) -> None:
        self.storage().delete(business_id, original_path(business_id, document_id))


def original_path(
    business_id: BusinessId, document_id: AccountingDocumentId
) -> ExportArchivePath:
    return ExportArchivePath(f"accounting-documents/{business_id}/{document_id}")


def build_accounting_vault(
    settings: AppSettings, object_storage_client: ObjectStorageClientContract | None
) -> AccountingVault:
    key = settings.encryption_key
    if key is None or (
        settings.environment is DeploymentEnvironment.PRODUCTION
        and object_storage_client is None
    ):
        return AccountingVault(None)
    objects = object_storage_client or LocalDocumentObjects(
        Path(str(settings.recordings_directory))
    )
    return AccountingVault(
        EncryptedObjectExportArchiveStorageAdapter(
            client=objects,
            master_secret=key,
            previous_master_secrets=settings.previous_encryption_keys,
        )
    )
