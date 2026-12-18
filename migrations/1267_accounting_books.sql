-- Each tenant/month uses one deterministic document key. The shared factory
-- installs tenant RLS, role grants and the business deletion index.
select workshop.create_document_collection('accounting_books');
select workshop.add_lookup_column('accounting_books', 'created_at', 'bigint');
create index accounting_books_retention_idx on workshop.accounting_books (business_id, doc_created_at);
