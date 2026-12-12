import pytest

from app.adapters.documents.accounting_vault import AccountingVault
from app.adapters.exports.encrypted_object_export_archive_storage_adapter import (
    EncryptedObjectExportArchiveStorageAdapter,
)
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.strings import PlatformSecret
from tests.security.previous_key_fakes import DictObjectStorage


def test_tenant_paths_and_key_rotation_preserve_file_isolation() -> None:
    objects = DictObjectStorage()
    old, new = (
        PlatformSecret("offline-test-old-key"),
        PlatformSecret("offline-test-new-key"),
    )
    one, two, doc = BusinessId(), BusinessId(), AccountingDocumentId()
    original = b"Private test receipt"
    first = AccountingVault(EncryptedObjectExportArchiveStorageAdapter(objects, old))
    first.put(one, doc, original)
    assert original not in next(iter(objects.objects.values()))
    rotated = AccountingVault(
        EncryptedObjectExportArchiveStorageAdapter(
            objects, new, previous_master_secrets=[old]
        )
    )
    assert b"".join(rotated.read(one, doc) or ()) == original
    assert rotated.read(two, doc) is None
    rotated.delete(two, doc)
    assert b"".join(rotated.read(one, doc) or ()) == original
    rotated.delete(one, doc)
    rotated.delete(one, doc)
    assert not objects.objects


def test_missing_encryption_fails_closed() -> None:
    with pytest.raises(ExternalServiceError):
        AccountingVault(None).put(BusinessId(), AccountingDocumentId(), b"private")
