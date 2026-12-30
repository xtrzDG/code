"""Stored tariff snapshots preserve the checked amounts across upgrades."""

import json

import pytest
from pydantic import ValidationError

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.schemas.domain.assistants import AssistantVersionDocument
from app.schemas.typings.knowledge.prefixed_id import KnowledgeItemId
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from tests.storage.document_evolution.evolution_files import REPOSITORY_FILES


def test_v12_base_only_tariffs_are_read_without_losing_ids_or_amounts() -> None:
    collection = DocumentCollectionName("assistant_versions")
    stored = REPOSITORY_FILES.read_golden_text(collection, 12)
    item_key, old = next(iter(json.loads(stored)["offer_prices"].items()))
    codec = PersistedDocumentCodec(AssistantVersionDocument, collection)
    version = codec.decode(stored)
    prices = version.offer_prices
    assert prices is not None
    price = prices[KnowledgeItemId(item_key)]
    assert price.amount_minor == old["amount_minor"]
    assert price.currency_code == old["currency_code"]
    assert price.seasonal_rates is None
    assert codec.decode(codec.encode(version)).offer_prices == prices


def test_conflicting_entries_for_an_item_do_not_silently_replace_its_price() -> None:
    collection = DocumentCollectionName("assistant_versions")
    stored = json.loads(REPOSITORY_FILES.read_golden_text(collection, 13))
    [entry] = stored["offer_price_entries"]
    stored["offer_price_entries"].append({**entry, "price": {"amount_minor": 0}})
    with pytest.raises(ValidationError, match="only once"):
        AssistantVersionDocument.model_validate_json(json.dumps(stored))
