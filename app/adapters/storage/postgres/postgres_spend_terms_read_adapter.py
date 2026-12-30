"""Read a tenant's variable-volume terms alongside its normal guard limits."""

from typing import LiteralString

from app.adapters.storage.persisted_document_codec import PersistedDocumentCodec
from app.adapters.storage.postgres.platform_transaction import (
    read_document_text,
    storage_errors_translated,
)
from app.adapters.storage.postgres.read_sessions import read_session_connection
from app.adapters.storage.postgres.scoped_transactions import fetch_in_scope
from app.clients.postgres.postgres_connection_pools import PostgresConnectionPools
from app.contracts.spend_terms_reads import SpendTermsReadAdapterContract
from app.contracts.storage import StorageScopeContract
from app.schemas.domain.billing import SubscriptionDocument
from app.schemas.domain.business_limits import BusinessLimitsDocument
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.utilities.spend.spend_keys import business_limits_id_of
from app.utilities.storage.storage_scoping import require_tenant_scope

# find_current_subscription orders by the document's creation and period start.
# Its first row wins a tie in insertion order. Both lookups use tenant indexes;
# filtering out fixed packages BEFORE choosing the current row would revive an old one.
TERMS: LiteralString = """
select
    (select document::text from workshop.business_limits
     where business_id = %(business)s and document_key = %(limits)s),
    (select case when jsonb_typeof(document->'custom_volume') = 'object'
                 then document::text end
     from workshop.subscriptions where business_id = %(business)s
     order by (document->>'created_at')::bigint desc,
              (document->>'period_start')::bigint desc, created_at, row_sequence
     limit 1)
"""


class PostgresSpendTermsReadAdapter(SpendTermsReadAdapterContract):
    def __init__(
        self,
        connection_pools: PostgresConnectionPools,
        storage_scope: StorageScopeContract,
    ) -> None:
        self._pools = connection_pools
        self._scope = storage_scope
        self._limits = PersistedDocumentCodec(
            BusinessLimitsDocument, DocumentCollectionName("business_limits")
        )
        self._subscriptions = PersistedDocumentCodec(
            SubscriptionDocument, DocumentCollectionName("subscriptions")
        )

    def read_terms(
        self, business_id: BusinessId
    ) -> tuple[BusinessLimitsDocument, SubscriptionDocument | None]:
        scope = require_tenant_scope(self._scope.current(), "spend terms")
        pool = self._pools.for_scope(scope)
        key = business_limits_id_of(business_id)
        parameters = {"business": str(business_id), "limits": str(key)}
        with storage_errors_translated("spend terms"):
            with read_session_connection(pool, scope) as connection:
                rows = (
                    None
                    if connection is None
                    else connection.execute(TERMS, parameters).fetchall()
                )
            if rows is None:
                rows = fetch_in_scope(pool, scope, TERMS, parameters)
        limits, subscription = rows[0]
        return (
            BusinessLimitsDocument(id=key, business_id=business_id)
            if limits is None
            else self._limits.decode(read_document_text((limits,), "business_limits")),
            None
            if subscription is None
            else self._subscriptions.decode(
                read_document_text((subscription,), "subscriptions")
            ),
        )
