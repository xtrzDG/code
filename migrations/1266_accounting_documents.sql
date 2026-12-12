-- Feature-flagged accountant originals and extracted fields, owner access only.
select workshop.create_document_collection('accounting_documents');
select workshop.create_document_collection('accounting_settings');
select workshop.add_lookup_column('accounting_documents','priority','bigint');
select workshop.add_lookup_column('accounting_documents','vendor_key','text');
select workshop.add_lookup_column('accounting_documents','original_hash','text');
create index accounting_priority_idx on workshop.accounting_documents(business_id,doc_priority,row_sequence);
create index accounting_vendor_idx on workshop.accounting_documents(business_id,doc_vendor_key,row_sequence);
create index accounting_hash_idx on workshop.accounting_documents(business_id,doc_original_hash,row_sequence);
select workshop.add_lookup_column('accounting_documents', 'month', 'text');
select workshop.add_lookup_column('accounting_documents', 'spend_currency', 'text');
select workshop.add_lookup_column('accounting_documents', 'spend_category', 'text');
select workshop.add_lookup_column('accounting_documents', 'spend_amount', 'bigint');
create index if not exists accounting_documents_month_idx
    on workshop.accounting_documents (business_id, doc_month, created_at, row_sequence);
select workshop.add_lookup_column('accounting_documents', 'auto_kind', 'text');
select workshop.add_lookup_column('accounting_documents', 'correct_fields', 'bigint');
select workshop.add_lookup_column('accounting_documents', 'audited_fields', 'bigint');
select workshop.add_lookup_column('accounting_documents', 'state', 'text');
select workshop.add_lookup_column('accounting_documents', 'created_at', 'bigint');
create index accounting_week_idx on workshop.accounting_documents(business_id,doc_created_at,doc_state);
-- Grouped monthly spend and platform-wide precision can read the totals from the index.
create index accounting_spend_idx
    on workshop.accounting_documents (business_id, doc_month, doc_spend_currency, doc_spend_category)
    include (doc_spend_amount);
create index accounting_precision_idx
    on workshop.accounting_documents (doc_auto_kind)
    include (doc_correct_fields, doc_audited_fields);
