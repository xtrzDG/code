"""A future disputed field may add evidence, but known accounting values stay strict."""

import json

import pytest
from pydantic import ValidationError

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.clients.postgres.postgres_connection_pool_client import (
    PostgresConnectionPoolClient,
)
from app.schemas.domain.accounting_documents import AccountingDocument
from app.utilities.storage.accounting_collection import ACCOUNTING_DOCUMENTS_COLLECTION
from app.utilities.storage.storage_scope_context import StorageScopeContext
from tests.storage.conftest import PostgresCollectionFactory
from tests.storage.document_evolution.evolution_files import REPOSITORY_FILES

CODEC = PersistedDocumentCodec(AccountingDocument, ACCOUNTING_DOCUMENTS_COLLECTION)


def accounting_example() -> AccountingDocument:
    return AccountingDocument.model_validate_json(
        REPOSITORY_FILES.read_golden_text(ACCOUNTING_DOCUMENTS_COLLECTION, 2)
    )


@pytest.mark.parametrize("version", ["1", "2", "3"])
def test_only_a_newer_writer_can_add_an_unknown_money_field(version: str) -> None:
    original = accounting_example()
    row = original.model_dump(mode="json")
    row["schema_version"] = version
    row["readings"][0]["evidence"]["service_charge"] = {"new_format": [7]}
    row["resolved"]["service_charge"] = {"new_format": [7]}

    text = json.dumps(row)
    with pytest.raises(ValidationError, match="service_charge"):
        AccountingDocument.model_validate_json(text)
    if version == "3":
        assert CODEC.decode(text) == original
    else:
        with pytest.raises(ValidationError, match="service_charge"):
            CODEC.decode(text)


@pytest.mark.parametrize("invalid", ["resolved", "evidence", "state"])
def test_a_new_field_never_hides_an_invalid_known_value(invalid: str) -> None:
    row = accounting_example().model_dump(mode="json")
    row["schema_version"] = "3"
    row["resolved"]["service_charge"] = {"new_format": [7]}
    expected: tuple[str | int, ...]
    if invalid == "resolved":
        row["resolved"]["total"] = []
        expected = ("resolved", "total")
    elif invalid == "evidence":
        row["readings"][0]["evidence"]["total"]["page"] = "invalid"
        expected = ("readings", 0, "evidence", "total", "page")
    else:
        row["state"] = "unreleased_state"
        expected = ("state",)

    with pytest.raises(ValidationError) as caught:
        CODEC.decode(json.dumps(row))
    assert [failure["loc"] for failure in caught.value.errors()] == [expected]


def test_reading_the_newer_postgres_row_preserves_its_unknown_values(
    postgres_collections: PostgresCollectionFactory,
    connection_pool: PostgresConnectionPoolClient,
    storage_scope: StorageScopeContext,
) -> None:
    original = accounting_example()
    documents = postgres_collections(
        AccountingDocument, str(ACCOUNTING_DOCUMENTS_COLLECTION)
    )
    key = str(original.id)
    row = original.model_dump(mode="json")
    row["schema_version"] = "3"
    row["resolved"]["service_charge"] = {"amount": 731}
    row["readings"][0]["evidence"]["service_charge"] = {"rect": [1, 2, 3, 4]}
    with storage_scope.scoped_to_business(original.business_id):
        documents.upsert(key, original)
        with connection_pool.transaction() as connection:
            connection.execute(
                "select set_config('app.business_id', %s, true)",
                (str(original.business_id),),
            )
            updated = connection.execute(
                "update workshop.accounting_documents set document = %s::jsonb "
                "where document_key = %s",
                (json.dumps(row), key),
            )
            assert updated.rowcount == 1
        assert documents.get(key) == original
        with connection_pool.transaction() as connection:
            connection.execute(
                "select set_config('app.business_id', %s, true)",
                (str(original.business_id),),
            )
            stored = connection.execute(
                "select document from workshop.accounting_documents "
                "where document_key = %s",
                (key,),
            ).fetchone()
            assert stored == (row,)
