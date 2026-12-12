# Owner documents

For payments, statement import and month-end exports see the [cash book](accounting-cash-book.md).

An owner opens **Settings → Documents** when the platform includes their business in the `accounting_documents` flag. Its default rollout is zero. A pilot can enable individual business IDs through the existing admin controls. Disabling the flag stops new uploads, reading, downloads and reminders. Existing retention and business erasure continue.

## Upload and forwarding

Upload a receipt, invoice, contract or permit as a static JPEG, PNG, WebP or PDF. Photos are limited to 16 million pixels, PDFs to 100 pages, and every original to 5 MiB. A bounded parser handles the actual file format in an isolated child process. It rejects password-protected PDFs, active objects, attachments, animations and files that do not match their declared type. The feature provides record organisation. It offers no tax or legal advice.

A business can also receive originals through a configured inbound attachment relay. A verified owner who signs in by e-mail sees the business address in Settings. The operator must provision an inbound domain, mail routing and an authenticated relay, review the receiving provider’s retention, location and processor terms, and configure `DOCUMENTS_MAIL_DOMAIN` and `DOCUMENTS_MAIL_SIGNING_KEY` together. The relay authenticates the original sender, passes a signed event with a stable delivery identity and one attachment, and prevents unauthenticated sender assertions. The API checks the signature, recipient, timestamp, business flag, and verified owner's sender address before it accepts the file. The [relay contract and setup](accounting-email.md) describe the integration. The same upload limits, encrypted storage and duplicate checks apply. No mailbox is provisioned by this application.

## What is checked automatically

Each original is read twice by the configured OpenAI Responses integration. The second prompt receives the original without the first answer. Optional `DOCUMENTS_VERIFICATION_MODEL` selects another model for the second pass. Neither pass has tools. The spend brake admits at most 60 document extractions per business per hour (up to two model calls each). Unavailable extraction preserves the file and leaves it outside spend.

The policy compares issue, due and expiry dates, total, subtotal, tax, currency, issuer, receipt type, category and an optional tax identifier. Currency amounts are converted to integer minor units before comparison. The total must equal the printed subtotal plus tax when all three are present. The normal rounding tolerance is one minor unit. Two readings can reproduce the same transcription error. When the original omits a subtotal or tax, the arithmetic check cannot independently validate its total. The synthetic evaluation includes such a common error. The issue date may be at most 3,653 days old and cannot be in the future in the business time zone. Due dates must be later than issue dates and expiry cannot precede issue. Mixed currencies require clarification. After the owner chooses a currency, only amounts printed in that currency are offered for confirmation. Foreign minor units are never reinterpreted as amounts of the chosen currency. Tax identifiers are checked against supported country formats. Missing or unverified optional facts stay blank. Category never holds up acceptance.

A document with agreeing financial facts and dates and passing checks is accepted automatically. A mismatch asks about one field at a time, with source alternatives and a crop when the readings located the field. The owner can open the original, select the printed value or enter a correction. An unreadable source asks for another photo. A successful replacement keeps the old original marked superseded. The owner can undo automatic acceptance, correct any field and choose whether to include the record in spend. The history gives the time, action and fields changed.

Matching uses the original SHA-256 or the same normalised vendor, currency, amount within one minor unit and date within one day. It only consults the current business. A possible duplicate requires a choice; both originals survive. Confirmed duplicates do not contribute to spend. Vendor memory carries forward a stable category or a supported tax identifier after two recent owner confirmations. Strict mode starts with the first upload, lasts 28 days by default, requires three confirmations for vendor memory and requires exact subtotal arithmetic. An owner can override it in Settings. Memory never supplies a date, amount or currency.

## If automatic reading is unavailable

An upload saves the encrypted original before it contacts the model. A missing key, provider balance or capacity, timeout, invalid response, or failure of either of the two reads puts the document into `extraction_unavailable` with `can_retry` true. A spending limit pauses it in the same state. The weekly summary counts these separately in `retryable`. Only a completed pair of readings can decide that a better image is needed.

The owner can retry the same original from its menu. `POST /v1/businesses/{business_id}/documents/{document_id}/retry` takes `expected_updated_at` from the document and returns the current document view. A stale revision or a repeat while processing receives 409. Review, downloads, retention and deletion remain available as usual. The history records each retry and result on the same document. On refresh, a saved original whose processing has stalled for over an hour can be retried directly from the list. The maintenance job also recovers interrupted uploads, including originals written just before the database could record the successful save. A late result cannot replace a newer decision.

The platform checks the aggregate `document_extraction_unavailable` signal. One failed provider attempt or interrupted extraction can open the alert on the next alert check. Per-owner rate limits do not represent a provider outage. The signal contains no document names, content, customer identifiers or provider errors.

## Notifications, monthly totals and export

The maintenance worker sends one summary after each active week, with counts of processed and verified documents and outstanding questions or unreadable files. The signed link opens the workspace. Confirmed due and expiry dates also receive a timely reminder in the seven days leading up to the deadline. Owner e-mail and push use the existing outbox and recipient controls. Notice content excludes vendor, filename, amounts and document text.

Monthly spend groups included, accepted records by category and currency. There is no currency conversion. The owner can download the month’s CSV or one ZIP with the CSV and originals under generated filenames. The CSV includes subtotal, tax, total, dates, original reference and inclusion status, with spreadsheet-safe escaping. An export without a month filter includes undated files. Downloads remain the owner’s responsibility.

## Storage, erasure and measurement

The existing EU object store holds authenticated, tenant-derived encrypted originals. The keyring supports rotation. Production requires configured storage and a stable key. Local development can use encrypted files under the recordings directory. Tenant-scoped PostgreSQL records with row-level security hold extracted readings, crop coordinates, source and vendor digests, decisions and corrections. The platform audit log records access, actor, document ID and action without source text. Owner-accessible histories follow the original’s retention.

The business’s existing file-retention setting applies from upload. The daily job removes originals and metadata even after rollback. Deletion from the cabinet and closure of a business erase its originals. The deletion ledger rejects late writes, and file erasure waits for a previously admitted upload before it sweeps stored originals. The existing backup expiry and deletion ledger apply. Downloaded files are under the recipient’s control.

The platform-admin precision metric compares nonblank fields and type from the original automatic acceptance against the latest explicit owner correction or confirmation. It reports correct and audited fields, precision, and a 99% target. Without labels it reports no estimate. Corrections are a self-selected sample; the ratio does not establish the accuracy of all production documents. The offline document evaluation replays two independent synthetic readings against labelled sources and reports field precision and the share of documents requiring no action.

## Future design — independent payment matching

An optional later integration could match a document against bank/card transactions via Plaid or already authorised Stripe/Square transaction data. Obtain separate owner consent, use read-only scopes, and define processor, retention and deletion terms before connecting. Match within the business on amount, currency, merchant and settlement-date window. Partial payments, fees, refunds and ambiguous candidates need explicit handling. Record the source and confidence separately, and allow the owner to remove a link. The MVP implements no bank or payment-matching integration.
