# Cash book and monthly reconciliation

This is an optional owner workflow inside [Documents](accounting-documents.md).
The existing `accounting_documents` flag has a zero default rollout. The owner
can use cash entries and statement files even if the document reader is down.
No bank login, payment processor credentials or LLM are involved in the journal.

## The shortest path through a month

1. Open **Accountant** (on a phone, **More → Accountant**). Select the month of the actual
   payments. Check the displayed deletion date before entering data.
2. Import one CSV for that month or enter a cash movement. Check the date
   format, amount sign, currency and description in the preview. Use a stable
   transaction reference from the bank whenever available. Keep that mapping
   on subsequent imports. Mark transfers and refunds before posting.
3. Review unmatched documents. An accepted invoice proves its printed amount.
   It does not prove that money moved. Match an existing expense or record the
   actual payment. Only record a new movement if the payment is missing.
4. Compare the combined opening and closing balances of all tracked accounts
   in each currency with the book. Investigate the difference, including fees,
   withheld settlements, missing cash or transfers. A zero difference alone
   cannot verify categorisation or detect two offsetting errors.
5. Close, download the journal archive and download the separate originals
   archive if needed. Give the accountant both through a channel you control.
   A closed period can be reopened explicitly. Void and replace a wrong entry.
   The original entry and the action history remain visible until erasure.

## Money, dates and matching

Transactions use positive integer minor units. Currency precision determines
the decimal scale, including zero and three decimal places. There is no FX
conversion or combined total across currencies. The date is the local business
calendar date of the payment. A future payment cannot be posted.

| Movement | Cash | Counterpart | Effect on cash result |
| --- | --- | --- | --- |
| Income | debit | credit sales | increases |
| Customer refund | credit | debit sales | decreases |
| Expense | credit | debit expense category | decreases |
| Supplier reimbursement | debit | credit expense category | increases |
| Transfer in | debit | credit clearing | none |
| Transfer out | credit | debit clearing | none |

The export projects two postings per active movement. Monthly debit and
credit are turnover for that period. Opening and closing balances are
reconciliation evidence, outside the journal. The reported result equals
sales after customer refunds minus expenses after supplier reimbursements.
Cash movement adds net transfers. Difference equals the statement closing
balance minus the opening balance minus cash movement.

An imported expense can match one accepted spend document when the normalised
vendor, amount and currency agree, the dates are at most three days apart and
there is exactly one candidate on each side. Older unlinked payments also
compete. The owner can unlink a match. Manual linking still requires a unique
unpaid source and the exact amount and currency. The owner can check the
document independently in the document list.

The client parses CSV locally. It sends only the selected fields of up to 500
rows per request. The backend stores digests for replay detection. A repeated
reference with changed transaction facts rejects the batch. Changing a
category or switching expense to outgoing transfer cannot create a second
debit on replay. Mixing referenced and unreferenced imports of a matching
movement across files can return a conflict. A manual payment with the same
signed amount, currency, similar description and close date can also conflict.
Check the original statement, void an actual duplicate or correct the mapping
before retrying. No rows from a rejected batch are persisted.

Without references the identity includes date, currency, signed amount,
normalised description and occurrence number within the batch. Two identical
rows in a file remain two movements. Two independent files with an identical
anonymous movement are indistinguishable. The replay count needs review.
Use distinct bank references from the start or combine the source rows before
import. For historical corrections keep a copy of the original bank file.

## Boundaries and export

- One combined cash book per business and calendar month. Up to 2,000 rows,
  including voids, and 1,000 source documents. Overflow fails explicitly.
  The file picker accepts CSV up to 1 MiB. The owner should exclude account
  numbers, card data and unrelated personal details from descriptions.
- A payment in another month, a split payment and one bank payout covering
  several invoices require an external reconciliation. Record the cash in the
  payment month. Never move an issue date to make a payment appear matched.
  An unlinked document can already be paid, including in a different month.
- The book reports actual cash activity. It does not calculate taxes, payroll,
  depreciation, accruals or jurisdiction-specific filings. It offers no tax or
  legal advice. Direct bank and Stripe/Square matching remain design work.
- Each mutation holds the tenant document lock, checks the expected revision,
  and writes the book and audit event transactionally. Closing requires
  matching balances in every currency with activity and resolved questions
  among the selected month's source documents. An undated exception cannot
  be assigned to a month. Check the separate exceptions list too.
- Correction, removal or arrival of supporting evidence can make a closed
  period stale. An amount mismatch also flags open books. Reopen when needed,
  unlink or replace an affected movement and reconcile again. Stale books
  cannot produce an accountant archive.
- The financial ZIP contains `period.csv`, `journal.csv`, `trial_balance.csv`,
  `reconciliation.csv`, `documents.csv`, `history.csv` and `voided.csv`.
  Signed numeric values remain numeric, spreadsheet formulas in text are
  neutralised, and generated filenames contain no customer-supplied paths.
  The document ID joins a payment to the separate originals manifest.
- The business file-retention setting applies to the whole month from the
  first save. Later changes do not restart this clock. The deadline shown for
  an empty month is an estimate. Original files expire separately from upload.
  An expired book is read-only until the daily purge. Before purge the owner
  can also retrieve retained data in the full business archive, including
  `accounting_books.json` in format 3, even after a flag rollback. After purge
  the platform cannot reconstruct the book from receipts. Keep exported copies
  separately. Voiding changes totals and preserves evidence. Business erasure
  removes the retained book.

## Release and verification

Apply migration 1267 before deploying the API and the cabinet. Leave the
flag off pending privacy and DPA review. Use a test tenant with synthetic
data. Verify denied access by staff and another tenant, recovery from a
revision conflict, a duplicate import, a non-zero difference, stale
evidence, archive totals and expiry. Use the real PostgreSQL integration
tests under `tests/storage`, the book tests in `tests/accounting`, and
`web/e2e/accounting-documents.spec.ts` against the local fake providers.
