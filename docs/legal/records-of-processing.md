# Records of processing activities (GDPR article 30)

The platform's record, kept in writing and given to the Garante on
request (article 30(4)). Part A is the platform as controller (article
30(1)), part B as processor for each business (article 30(2)). Fields in
square brackets are the operator's details, filled in before production
like the other legal texts (`docs/legal/README.md`). The risks and
measures are assessed in `docs/security/dpia.md`; classes and transfers
are in `docs/security/data-classification.md`.

Reviewed: 2026-12-12. Review with every release that adds a personal-data
field, a purpose or a vendor (the pull request template's "Records of
processing" item) and at least every six months;
`tests/legal/test_records_of_processing.py` fails when the review is older
than that or a sub-processor of the DPA's list is missing below.

**Controller / processor:** [operator name, address, VAT number].
**Contact for data protection:** [privacy contact e-mail]; the privacy
lead (the founder unless `docs/operations/contacts.md` names another
person). **Data protection officer (article 37):** not designated; the
assessment and the threshold at which one is appointed are in
`docs/security/regulatory-register.md` (for the lawyer's confirmation).
**Representative in the EU:** not needed (established in the EU) [or
name]. **Hosting of everything below:** Render (Frankfurt; Render
Services, US, under SCCs for support access); backups encrypted at
another EU provider.

## A. The platform as controller

| Activity | Purpose and basis | People | Data | Recipients | Transfers outside the EEA |
| --- | --- | --- | --- | --- | --- |
| Accounts and sign-in | run the cabinet; contract (art. 6(1)(b)), security (art. 6(1)(f)) | owners, staff, platform admins | name, phone, e-mail, sign-in codes (hashed), sessions, passkeys, TOTP seeds (sealed), devices, IP addresses | Twilio (codes by SMS), the e-mail provider, Meta (codes by WhatsApp), Cloudflare (Turnstile) | Twilio: US, BCRs; Cloudflare: DPF and SCCs (IP and browser signals on risky sign-ins only) |
| Billing | invoices and payments; contract, legal obligation (art. 6(1)(c)) | owners, the businesses' billing contacts | billing details, invoices, payment references (never card numbers) | Stripe, Flitt, the accountant | Stripe: DPF and SCCs; Flitt: Georgia, SCCs |
| Security and audit | detect misuse, prove who did what; legitimate interest | owners, staff, admins, customers named by id | audit entries (ids, IP addresses), security events | none outside the platform | none |
| Operations telemetry | keep the service running; legitimate interest | everyone, scrubbed | errors, traces, metrics (no personal data by design) | Sentry (EU), the OTLP collector (EU) | Sentry's US support access under SCCs |
| Public site and growth | attribution of sign-ups with consent (cookie banner, art. 122 Codice privacy), web vitals; campaign visits of the public site without a cookie (the link's `ref` and utm values, kept 90 days) and the link's values carried to the sign-up | visitors | first-touch campaign tags, referrer host, landing path; vitals buckets; per visit: page path, link values, referrer host, country (Cloudflare's guess), browser User-Agent, never the IP address | none | none |
| Owner-requested onboarding test call | demonstrate the owner's saved service in a private call at the owner's request, as part of the account service (art. 6(1)(b)) | an owner signed in with their verified phone number | destination number, interface language, service name and price, call audio in transit | ElevenLabs (dedicated EU-residency agent), Twilio (dedicated telephone line) | ElevenLabs EU residency, Twilio US and Ireland under its Binding Corporate Rules as recorded in the vendor register |
| Owner communications | service notices, breach notices (DPA 12.1), sub-processor notices | owners | name, phone, e-mail | the e-mail provider, Twilio | Twilio: BCRs |

## B. The platform as processor (for each business)

**Controllers:** every business with an accepted DPA (the table
`dpa_acceptances`, the business's owners as its contact; Settings →
Data protection). **Sub-processors:** DPA section 8 and
`docs/operations/vendor-register.md`.

| Processing on the business's behalf | People | Data | Sub-processors (location, safeguard) |
| --- | --- | --- | --- |
| The assistant in chats, messengers and the hosted chat page | the business's customers and visitors | messages, voice notes, photos, names, phones, messenger ids, language | OpenAI (EU residency; also the knowledge search's embeddings); Meta (Ireland, onward DPF and SCCs); Telegram (no SCCs, only when turned on); Langfuse (EU, traces 30 days) |
| Owner document organisation, two independent readings, automatic checks, exception resolution, weekly and deadline notices, and accountant exports (opt-in) | suppliers, employees, customers and signatories named in owner uploads | receipt, invoice, contract and permit files, financial fields, tax identifiers, dates, crop coordinates, duplicate fingerprints, vendor preferences and correction history | Approved inbound mail relay when configured, EU object storage, OpenAI (existing EU residency configuration), e-mail provider and browser push services for generic owner notices. The owner downloads and chooses the accountant recipient. |
| Cash bookkeeping, reconciliation and owner-directed exports (opt-in) | owner, employees, customers, suppliers and other counterparties in statement text | selected statement fields, references processed for fingerprints, payment dates, descriptions, amounts, currencies, classifications, balances, evidence links and change history | existing business database and hosting, no bank connector or model for statement processing |
| Calls, transcripts and recordings | callers | call audio, transcripts, caller number, recordings (only when the owner turns them on) | ElevenLabs (EU residency); Zadarma or the business's telephony (in transit); EU object storage |
| Contacts and the team's card | customers | name, phones, channel ids, tags, VIP, block, marketing consent (when, where, by whom, wording version) | none beyond storage |
| Bookings, requests, handoffs, waitlist | customers | dates, party, services, notes (allergies possible) | Google Calendar, Cal.com (when connected; Google: DPF and SCCs) |
| Notifications to the team | staff | the booking or request they are told about | the e-mail provider, Twilio, Telegram (staff chats the business chose), web push services (browser notifications, end-to-end encrypted; outside the EEA under each browser vendor's terms) |
| Campaigns (marketing, with consent only) | customers who agreed | contact, language, past visit | the channel the customer booked in |
| Quality sampling (the business may turn it off) | customers | sampled conversations, phones and e-mails blanked | Anthropic (US, SCCs) |
| Exports and erasures on request | customers | everything of one customer | none |

## Retention

For the onboarding call the platform requests recording off. The dedicated
agent must have recording, post-call callbacks and conversation retention
disabled before the test line is enabled. The verified number remains part
of the owner's existing account and the service stays in the business's
knowledge. Provider configuration is in `docs/operations/runbooks/voice-outage.md`.

Each period is enforced by the job named; the constants are the ones
`tests/legal/test_data_classification.py` checks.

| Data | Kept | Deleted by | Defined in |
| --- | --- | --- | --- |
| Sign-in-code challenges | 24 hours | `purge_stale_rows`, daily | `OTP_CHALLENGE_RETENTION_SECONDS`, `app/use_cases/maintenance/purge_stale_rows_use_case.py` |
| Second sign-in steps, passkey challenges | 24 hours | `purge_stale_rows` | same module |
| Delivery logs (the outbox: what was sent to whom) | 30 days | `purge_stale_rows` | `DELIVERY_RETENTION_SECONDS`, same module |
| Webhook receipts and inbox events | 30 days | `purge_stale_rows` | `CHANNEL_RECEIPT_RETENTION_SECONDS` |
| Outbound webhook delivery log | 30 days | `purge_webhook_deliveries` | `app/utilities/integrations/webhook_schedule.py` |
| Missed calls | 90 days | `purge_stale_rows` | `MISSED_CALL_RETENTION_SECONDS` |
| Owner accounting documents and extracted fields | the business’s file retention period, from upload, or earlier owner deletion | `maintain_accounting_documents` daily, individual deletion and business file erasure | `app/use_cases/accounting/maintain_accounting_documents_use_case.py` |
| Monthly books, including voids, import fingerprints, balances and change history | business file retention from first save of each month | daily `maintain_accounting_documents` and business erasure, including after disabling the feature | `app/repositories/accounting_book_repository.py` |
| Conversations, notes, transcripts | the business's choice, 30 days to 10 years (730 days by default) | `purge_expired_personal_data`, daily | `app/schemas/domain/business_privacy_settings.py` |
| Records of model calls and their traces | 30 days at most | `purge_expired_personal_data` | `DEFAULT_LLM_TURN_RETENTION_DAYS` |
| Call recordings, files customers sent | the business's choice (90 days by default) | `purge_expired_recordings`, daily | `recording_retention_days`, `app/schemas/domain/businesses.py` |
| Contacts and their marketing consent | until the owner erases the customer or the business is deleted; a consent taken back stays recorded as taken back (proof) | the erasure, `delete_business` | `app/use_cases/compliance/contact_data_eraser.py` |
| The erasure ledger outside the database | ids and the moment of each erasure, as long as a backup older than it can be restored | never by the platform (the bucket key cannot delete) | `app/adapters/business_closures/bucket_contact_erasure_ledger_adapter.py` |
| Audit log | at least 365 days, purged at 1,095 days | the daily `purge_expired_audit_log` job (`workshop purge-audit-log` by hand if it was down) | `app/utilities/compliance/audit_retention.py` |
| Invoices | 10 years (civil code art. 2220) | kept when the business is deleted | `app/use_cases/businesses/deletion/delete_business_use_case.py` |
| Backups | 30 daily and 12 monthly copies | `workshop backup` retention | `docs/operations/backup-restore.md` |

## Security measures (article 32)

DPA section 9 lists them as applied; in short: per-business row-level
security (`migrations/1200_tenant_and_platform_roles.sql`), secrets and
recordings sealed with AES-256-GCM (`app/utilities/security/`), backups
encrypted with age in an EU bucket of another provider and proven by a
weekly restore drill, hashed sign-in codes with limits and a second
factor, audited views, exports and erasures in a hash-chained log, and the
incident and breach procedure of `docs/operations/incident.md`.
