-- 1269_invoice_paid_at_index
--
-- workshop:no-transaction
--
-- The index of the invoices' `paid_at` lookup column (1268): the outreach
-- page reads the invoices of every business paid within the last 30 days,
-- newest first. Built concurrently, so no write to invoices waits for it.

create index concurrently if not exists invoices_doc_paid_at_idx
    on workshop.invoices (doc_paid_at);
