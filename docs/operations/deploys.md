# Deploys, schema changes and rollbacks

How a commit reaches production, what a change must respect so that two
releases can run side by side, and how to roll back. The launch guide
(`docs/LAUNCH.md`, in Russian) covers the first setup on Render; this page
is for every release after it.

## The pipeline

```
pull request ──► CI (ci.yml: backend, cabinet, images, security, e2e)
      │ merge
      ▼
    main ──► CI again, then publish-images (signed, with provenance);
      │       zap.yml (DAST baseline of the running stack); after a
      │       Dependabot automerge, automerge.yml starts both itself
      │
      ├────► staging (render.staging.yaml)   deploys only when every GitHub
      │       check of the commit passed (autoDeployTrigger: checksPass)
      │
      │      deploy-smoke.yml: scripts/smoke.sh against staging and
      │      scripts/verify_images.sh for the deployed commit
      ▼ green, then a person approves (environment production-release)
  release ──► production (render.yaml)       checksPass again, same commit
              deploy-smoke.yml: scripts/smoke.sh and verify_images.sh
              against production
```

- Every Render service (API, worker, cabinet) follows a branch with
  `autoDeployTrigger: checksPass`: a commit whose CI failed, or is still
  running, is never deployed.
- Staging is a production rehearsal (`render.staging.yaml`: the same image,
  `APP_ENV=production`, a real model, its own keys, test data only). It
  follows `main`; production follows `release`, which nothing reaches
  without a person: only the promote job of `.github/workflows/deploy-smoke.yml`
  moves it, forward only, to a commit of `main` that passed on staging, once
  a reviewer of the environment `production-release` approved the run
  (Review deployments). `PROMOTE_AFTER_STAGING_SMOKE=false` (repository
  variable) leaves that request out: run Deploy smoke test → staging by hand
  once staging runs main's newest commit (that run promotes it), then
  approve. The promotion waits for production's data tasks (`scripts/check_data_tasks.sh`).
- API, worker and cabinet of one environment follow the same branch, so
  they always deploy the same commit. Never deploy one of them from another
  commit by hand: the worker runs the same document and job code as the API.
- `scripts/smoke.sh <api-url> [cabinet-url]` checks `/healthz`,
  `/readyz` (the database answers, the release's migrations are applied),
  `/widget.js`, `/v1/auth/login-options`, the cabinet's `/login` (it answers,
  and its first HTML holds the form those sign-in options call for: e-mail
  where login codes go by e-mail only. A cabinet whose server cannot read
  the API opens on phone: where codes go by e-mail only that page is read
  three times, `SMOKE_LOGIN_READ_PAUSE_SECONDS` (2) apart, and then fails;
  a read again that names no form fails at once. Where a phone channel
  delivers codes both open on phone, so the check proves only that the
  page names its form. A first page that names no form, a release from
  before this check, is a `skip` line) and
  `/.well-known/security.txt` (below) and, with `SMOKE_WIDGET_BUSINESS_ID`,
  a test chat through the website widget (`/v1/widget/{business_id}/config`,
  a message accepted with `202` and the worker's answer polled from
  `/v1/widget/{business_id}/messages`, so the check also proves the worker
  runs). A path that must stay hidden fails when its status line says
  2xx, whatever becomes of the body after it; any other answer that is cut
  off or comes too late (`SMOKE_REQUEST_SECONDS`, 15) fails as `000`, with
  curl's cause on the line under it. CI runs the script's API checks against the
  freshly built backend image (without a cabinet address, and with
  `SMOKE_ALLOW_API_DOCS=1`: development serves `/docs`, `/redoc` and
  `/openapi.json`, so CI does not check that those are hidden).

### Signed images

CI publishes both images of every commit of `main` (pushed, or merged by
`.github/workflows/automerge.yml`, which then starts CI on `main` itself) to ghcr.io
(`assistant-workshop-backend` and `-web`, tagged with the full commit SHA)
with SLSA build provenance and a keyless cosign signature (`.github/workflows/ci.yml`, job
`publish-images`). Render builds its own images from the same commit, so
the signature does not sign what Render runs; it proves that the deployed
commit is one this repository's CI built, scanned (Trivy, SBOM) and passed
on `main` after review. Deploy smoke's `Signed images` job runs
`scripts/verify_images.sh <deployed commit>` for staging and production:

- the tag resolves to a digest, and everything is checked against it;
- cosign: the certificate names `.github/workflows/ci.yml` of this
  repository on `refs/heads/main`, issued by GitHub's OIDC provider, for
  exactly this commit;
- `gh attestation verify`: provenance signed by the same workflow, from the
  same commit and ref, built on a GitHub-hosted runner.

Images signed by another workflow or a fork fail this job, and the
promotion waits for it. This catches mistakes, not a deliberate bypass (the
job runs the deployed commit's own workflow). Against intent the boundary is
the protection of `release` (`.github/repository-settings.json`, checked
daily): the one key past it is `production-release`'s deploy key, which a
job of `main` receives only after a reviewer approved it.

The scan of the running stack (`.github/workflows/zap.yml`, SECURITY.md
"Dynamic scan") is a check of every commit of `main` as well, so
`checksPass` holds a commit with an unreviewed Medium finding back from
staging. The security contact is part of the smoke test: the cabinet's
`/.well-known/security.txt` must name a mailbox (`SECURITY_CONTACT_EMAIL`)
and an https `Canonical` address (`SITE_URL`).

To check a commit by hand: `GITHUB_REPOSITORY=<owner>/<repo>
scripts/verify_images.sh <commit>` with cosign, gh (`GH_TOKEN` with
`packages: read`) and docker logged in to ghcr.io.

### One-time setup

1. Create the `release` branch before production's Blueprint:
   `git push origin main:release`.
2. Create staging: Render → New → Blueprint → this repository, Blueprint
   path `render.staging.yaml` (the production rehearsal above, with its own
   OpenAI project and a small budget). Give it its own addresses, sign-in
   channel (an e-mail mailbox is enough) and keys, never production's.
3. In staging's cabinet create a smoke business with the website widget
   turned on and a live assistant (the widget refuses messages for a
   business that is not live, `409`); note its id.
4. GitHub → Settings → Environments: `staging` and `production`, with the
   variables `API_URL` and `CABINET_URL` (public addresses). For staging
   also `SMOKE_WIDGET_BUSINESS_ID` (step 3), with `SMOKE_EXPECT_REPLY` empty
   (a real model answers); production only if a model answer is wanted.
5. Render reports each deploy of a GitHub-connected service to GitHub as a
   deployment whose environment is the service's name
   (`workshop-staging-api`, `workshop-api`); a successful one starts the
   smoke workflow. Check Actions after the first deploy: if no run
   appears, relay a Render deploy webhook as a repository dispatch
   `render-deploy-succeeded` with `{"service": "<service name>", "sha":
   "<commit>"}`, or start the workflow by hand (Run workflow → staging or
   production; also when a promote job was "not allowed to deploy to
   production-release": that deployment named no branch).
6. The approval: `ssh-keygen -t ed25519 -N '' -f release-key`, the `.pub`
   as a deploy key with write access; the environment `production-release`
   with the reviewers of `.github/repository-settings.json`, branch `main`
   only and the secret `RELEASE_DEPLOY_KEY` (then delete both files); a
   ruleset on `release` like `main`'s whose only bypass is "Deploy keys";
   `backup-drill` gets branch `main` only as well.
7. The repository variable `PRODUCTION_API_URL` (the production API's
   public address): the promotion reads production's `/readyz` and refuses
   while a data task is open, or when the variable is missing.

## Database roles

Since migration 1200 the API and the workers connect with two login roles
of their own; the migration role (`DATABASE_URL`, the tables' owner) only
migrates and maintains. Row-level security follows the role a session
logged in with, not a setting the application could change: a tenant
session sees the rows of the business in `app.business_id` and nothing
else, even after `set app.bypass_rls = 'on'` (no policy reads that
setting any more). An SQL injection or a mistaken `platform_wide()` call
therefore cannot switch tenant isolation off
(`tests/storage/test_authorization_matrix_postgres.py` tries it). The
tenant role still trusts the business id the session sets itself: an
injection could `set app.business_id` to another business, an accepted
risk with its follow-up in `docs/security/threat-model.md`.

The platform role sees every row through a permissive `platform_access`
policy on each table (`using (true) with check (true)`), not through the
BYPASSRLS attribute: only a superuser may grant BYPASSRLS, which Render's
database user is not, and members do not inherit it from a group. The
effect is the same; the startup check refuses a tenant role that has
BYPASSRLS.

| Variable | Login role | Sees | Used by |
| --- | --- | --- | --- |
| `DATABASE_URL` | the migration role: owns the tables, member of `workshop_platform` | every row | `workshop migrate` (pre-deploy), backups, the restore drill, `workshop purge-audit-log` |
| `DATABASE_URL_TENANT` | member of `workshop_tenant` | one business's rows; no privilege at all on the tables whose rows name no business (people, their sessions and factors, the platform's own operations); `schema_migrations` read-only, `audit_log_entries` select and insert only | the tenant pool: everything in a business's scope |
| `DATABASE_URL_PLATFORM` | member of `workshop_platform` | every row | the platform pool: sign-in, the job queue, rate limits, `platform_wide()` work, the LISTEN connections |

`DB_POOL_SIZE` sizes the tenant pool, `DB_PLATFORM_POOL_SIZE` the platform
pool (default: a quarter of `DB_POOL_SIZE`, at least 2); a process holds
both plus one LISTEN connection (`docs/operations/capacity.md`,
"Connection budget"). Production refuses to start without both
addresses, and the API and every worker check their roles at start: a
tenant role that is a superuser, BYPASSRLS, a member of
`workshop_platform` or of the tables' owner, or not a member of
`workshop_tenant` (or a platform role that is a superuser, owns the
tables or is outside `workshop_platform`) stops production and logs a
warning elsewhere. So does a pool whose role cannot be checked at all: an
unreachable or wrong `DATABASE_URL_PLATFORM`, a revoked login, or a role
whose name is not an unquoted lowercase identifier (letters a-z, digits,
underscores; never a quoted name such as `"TenantApp"`). `/readyz` asks
both pools, so an instance whose platform pool stops answering later is
not ready either. Without the two addresses
(local development, tests) one pool on `DATABASE_URL` serves both scopes,
and only the queries' own business filters keep businesses apart.

### Setting the roles up (once per database server)

Before the first deploy of migration 1200, connect with `psql` as a role
with CREATEROLE (on Render: the database's own user; how to reach the
database follows the SQL) and run:

```sql
-- The groups. Migration 1200 creates them itself when its role has
-- CREATEROLE; a second run reports that they exist.
create role workshop_tenant nologin nosuperuser nobypassrls;
create role workshop_platform nologin nosuperuser nobypassrls;
-- The migration role (the user of DATABASE_URL) joins the platform group,
-- so the release before 1200, which connects as it, keeps every row.
grant workshop_platform to <migration role>;
-- The application's login roles, one per group, never a superuser.
create role workshop_tenant_app login nosuperuser nobypassrls
  nocreatedb nocreaterole in role workshop_tenant;
create role workshop_platform_app login nosuperuser nobypassrls
  nocreatedb nocreaterole in role workshop_platform;
\password workshop_tenant_app
\password workshop_platform_app
```

`\password` asks for the password at a terminal. Where nobody can answer
it (a job), leave those two lines out and write each password into its
`create role` statement:

```sql
create role workshop_tenant_app login password '<password>'
  nosuperuser nobypassrls nocreatedb nocreaterole in role workshop_tenant;
create role workshop_platform_app login password '<password>'
  nosuperuser nobypassrls nocreatedb nocreaterole in role workshop_platform;
```

Give each role its own long random password of letters and digits only
(40 characters, for example): with no symbols nothing needs URL-encoding
in the two addresses below.

On Render the database accepts no connection from outside: both
Blueprints set `ipAllowList: []`, so `psql` with the external connection
string (**Connect → External**) cannot connect as it is. Two ways work:

- Add your own IP address to the database's access list in the
  dashboard, connect with the external connection string, and remove the
  address again afterwards.
- Create a temporary cron job service in the database's region from the
  public image `postgres:16-alpine` that runs the SQL with `psql` against
  the internal connection string (Connect → Internal), run it once by
  hand and delete it afterwards: it holds the connection string and the
  passwords. The first production launch did this, for the SQL above and
  for the check of the roles (`docs/operations/go-live.md`, section 3).

A one-off job on `workshop-api` does not work before the API's first
successful deploy: Render refuses it ("service has no successful
deploy"), and the API cannot deploy before the roles exist.

Then set `DATABASE_URL_TENANT` and `DATABASE_URL_PLATFORM` on
`workshop-api` (the Blueprint asks for them, `sync: false`): the host,
port and database of `DATABASE_URL` (Connect → Internal) with the login
role and its password, for example
`postgresql://workshop_tenant_app:<password>@<internal host>:5432/<database>`.
In the Blueprint the workers and the nightly `workshop-backup` cron
copy both from the API (`fromService`; services created through
Render's API hold their own copies, see below): production settings
refuse any process without them, the backup's too, although
`pg_dump` itself connects as the migration role (`DATABASE_URL`) so
that the dump holds every business. Staging does the same
with its own roles and passwords. Only then deploy the release with 1200:
it refuses to start in production without the addresses, while the
release before it ignores them. When `workshop migrate` stops with
"must be a member of workshop_platform", the groups exist but the
migration role is not in `workshop_platform`: run the `grant` above and
deploy again. A `LIVE_EVENTS_DATABASE_URL` (a direct session past a
transaction pooler) should log in as the platform role too.

On a new environment the Blueprint's first sync creates the database
together with `workshop-api`, so the API's first deploy fails by design
("Production connects with two roles ...") and the roles are set up
after it. The two addresses alone do not make the next deploy pass:
production refuses to start until everything it requires is set
(`docs/operations/go-live.md`, "Production refuses to start"). In the
first production launch that deploy failed again; still missing were the
public addresses (`APP_BASE_URL`, `CABINET_BASE_URL`,
`CORS_ALLOWED_ORIGINS`), the five `RECORDINGS_S3_*` values, the live
Turnstile keys, a provider of login codes (`SMTP_*` there),
`OPENAI_API_KEY` and the seller (`SELLER_*`). The API started on the
first deploy after all of them were set, so set every required value
before deploying again.

In that launch Render also cancelled the creation of the services that
copy from the API (both workers and `workshop-backup`) when the API's
first deploy failed, and the later Blueprint sync that should have
created them failed at once, for a reason Render's API does not return
and that is not known yet. The two workers were then created through
Render's API with the Blueprint's settings and the values it copies from
`workshop-api`, as plain values: a change on `workshop-api` does not
reach them, so when a value that the Blueprint has the workers copy
changes there (one of the two addresses, a provider key), set it on both
workers as well. `workshop-backup` was created the same way later that
day, with `DATABASE_URL` and the two addresses as plain values (a
changed address goes on it too), and suspended at once: the rollback
command needs every service to exist ("Rollback", step 1), and the
backup must not run before its `BACKUP_*` values are set.

Docker Compose creates all of this at the first start of its database
volume (`docker/postgres/init/01-create-app-role.sh`, login roles
`workshop_tenant_app` and `workshop_platform_app` with the database
password). A volume created before 1200 has no login roles: run the SQL
above in `docker compose exec postgres psql -U postgres -d workshop`, or
start from a new volume.

## Two releases at once

During a Render deploy the old and the new instances serve together for a
while; the worker restarts on its own schedule; a rollback brings back the
previous release on data the newer one wrote. Migrations
(`preDeployCommand: workshop migrate`) run before the new code starts, while
the old code still serves. So every release must work with:

- the database schema of the next release (migrations are additive),
- documents written by the previous and by the next release, and
- jobs queued by the other release: any worker may claim them. A new job
  name or payload field follows the same expand rule as documents (the
  workers learn it one release before the API queues it).

The overlap also doubles the processes: every pool and LISTEN connection
of the API and the worker is open twice for a while. The connection
budget (`docs/operations/capacity.md`, checked by
`tests/platform/test_connection_budget.py`) counts that; a third API
instance or a larger `DB_POOL_SIZE` goes through it.

Website widget messages are queued for the worker (`202`) since the
release that moved them out of the request. Across that release either
order works: an old API instance still answers in the request, a new one
answers `202`, workers of both releases answer queued widget messages, and
a widget script from before that release (cached in a visitor's browser)
takes the `202` as an answer without text and shows the answer at its
next poll, only without the typing dots meanwhile.

The release with WhatsApp staff templates per language and channel health
(R9-CONNECT, `ChannelDocument` version 4) adds `whatsapp_staff_templates`,
`last_error_reason`, `last_inbound_at` and `last_outbound_at` and keeps
writing the single `whatsapp_staff_template` (the main language's
template, else the first), so the previous release still sends late staff
replies, in that one template. A version 3 row reads with its single
template as a list of one (upcaster). An old instance that saves a
WhatsApp channel during the overlap (a reconnect, the single-template
form, a delivery that marks it failing) writes version 3 without the new
fields: the list falls back to the single template and the owner adds the
other languages again; the activity times come back with the next
messages. `workshop migrate-documents --collection channels` after the
release is optional (reads upcast anyway).

The release with the admin's account actions and the client's story
(R13-ADMIN-ACTIONS, migration 1143, `SubscriptionDocument` and
`InvoiceDocument` version 3, `AuditLogEntryDocument` version 5) also
writes new enum values in the release that introduces them, an exception
to the enum rule below: six `AuditAction` values (`admin_trial_extended`,
`admin_discount_given`, `admin_credit_granted`, `admin_setup_fee_waived`,
`admin_invoice_marked_paid`, `admin_plan_overridden`). An old API instance
that lists an audit log holding such an entry may fail that page until the
overlap ends: nothing is lost. The timeline enums (`ClientTimelineKind`,
`ClientTimelineEvent`) are only answered by the API, never stored. The new
fields (a subscription's `discount` and `is_setup_fee_waived`, an
invoice's `discount_percent`, `discount_minor`, `credit_minor` and
`manual_payment`, an audit entry's `reason`) and the new collections
(`billing_credits`, `client_notes`, `client_health_changes`,
`admin_digest_states`) are unknown to the old release, which ignores them;
but an old worker that issues invoices during the overlap bills without
the discount and the credit, and an old instance that saves a subscription
(a renewal, a webhook) drops its discount and waiver: give them again
after the overlap (the audit log names them). Before rolling back past
that release, note that discounts, credit and waived fees stop applying.

The release with online-safe migrations (W12, migration 1122) added
trigger-filled lookup columns to `contacts`, `knowledge_items`, `bookings`
and `leads` that are empty for rows written before it. Since the data
tasks (below) their backfill runs by itself after every deploy; the old
manual `migrate-documents` and `backfill-lookup` steps are gone, and a
test (`tests/storage/test_data_tasks_on_postgres.py`) proves that such a
column fills and the lists that page by it come out complete.

The release with written booking confirmations (W16-BOOKING-CONFIRMATION,
`OutboundMessageDocument` version 6, no migration) also writes a new enum
value in the release that introduces it, an exception to the enum rule
below: the outbox kind `booking_confirmation`. An old worker that claims
the delivery job of such a row, or reads it among a guest's waiting
messages, fails the job, and the queue tries it again until a new worker
takes it: a confirmation is late during the overlap, not lost (it is
given up only past the booking's start). The website chat's confirmation
is a message of the conversation (`author: system`, `direction:
outbound`), which the old release stores and lists already but does not
show in the widget. Manage links (`/r/{token}`) are signed with a key
derived from `ENCRYPTION_KEY` and nothing is stored, so an old instance
answers their API with 404 during the overlap, and a rollback leaves the
links sent so far dead until the release is deployed again. Before
rolling back past that release, let the outbox drain (no `pending` rows of
the new kind).

The release with the spend guard (R12, migration 1142,
`AuditLogEntryDocument` version 5, `PlatformAlertStateDocument` version 3)
also writes new enum values in the release that introduces them, an
exception to the enum rule below: the audit action `spend_limit_reached`
(a business passed its hard daily spend limit) and the alert codes
`spend_spike` and `spend_budget`. An old API instance that lists an audit
log holding such an entry may fail that page, and an old alert job that
reads such an alert state fails that tick and runs again on the next,
both only during the overlap: nothing is lost. The new collections
(`business_limits`, `spend_limit_marks`) are unknown to the old release,
which ignores them: during the overlap an old instance answers model turns
and calls without the spend check and serves the website chat to any site.
The three new lookup columns of `usage_events` (`doc_kind`,
`doc_cost_micro_usd`, `doc_quantity`) are empty for rows written before
the migration, so the spend of a day that began before the deploy reads
low until the data task `backfill_lookup:usage_events.*` is done (a few
minutes after the deploy). A rollback needs nothing beyond the usual (the
old release ignores the new columns and collections).

The release with referrals and partners (R15, migration 1150,
`BusinessDocument` version 6, `BillingCreditDocument` version 2) also
writes a new enum value in the release that introduces it, an exception
to the enum rule below: the team role `agency` (an outside helper an owner
lets into the team, without billing). An old API instance reads a business
with such a member as invalid and fails that request, so add agency
members only once the deploy has finished; before rolling back past that
release, change every agency member to staff or remove them. The new
fields (a business's `referred_by` and `hides_powered_by`, a credit line's
`referral_of`) and the new collections (`partners`, `referral_codes`,
`referrals`, `commission_entries`) are unknown to the old release, which
ignores them; but during the overlap a business created on an old
instance is referred by nobody, a payment an old instance books earns no
commission and no month of credit (grant the month by hand: the referral
row names the business), and an old instance that saves a business drops
who referred it and a Plus owner's hidden "Powered by" link (choose it
again after the overlap).

The release with the subscription lifecycle (R14-SUB-LIFECYCLE,
migration 1161, `SubscriptionDocument` version 4, `BillingCreditDocument`
version 3) follows the enum rule below: it knows the subscription status
`paused` and the billing notices `pause_started` and `pause_ended`, but
`paused` sits behind the closed release gate `subscription_pause`, so no
pause is offered or stored even with `SUBSCRIPTION_PAUSE_ENABLED=true`.
The next release opens the gate; pausing then also needs the flag (default
`false`): turn it on once that release serves everywhere (an environment
change, a restart). Before rolling back past the release that opened the
gate, turn the flag off, let running pauses end or resume them in the
cabinet (no subscription with status `paused`), or the previous release
cannot read those subscriptions. The new fields (a subscription's
`pause_starts_at` and `pause_until`, a credit line's `save_offer_for`) and
the new collection `subscription_events` (cancellation reasons, offers,
pauses, win-back messages) are unknown to the old release, which ignores
them; but an old instance that saves a subscription during the overlap (a
renewal, a webhook) drops a pause scheduled just before (schedule it
again after the overlap), and an old instance that cancels records no
reason. The new periodic jobs `run_subscription_pauses` and
`send_win_back_messages` run only on new workers.

The release with the service levels (W15-METRICS, migration 1163,
`PlatformAlertStateDocument` version 4) also writes new enum values in the
release that introduces them, an exception to the enum rule below: the
alert codes `answer_budget_fast_burn`, `answer_budget_slow_burn`,
`api_budget_fast_burn` and `api_budget_slow_burn`. Only the
`platform_alerts` job writes them, each episode stored under its code, and
every reader asks for the codes it knows by key (the alerts job, the
system page, the status page), so an old instance never reads one. A
rollback leaves the four states unread; nothing needs cleaning. The new
collections (`service_level_slots`, `service_level_hours`) are unknown to
the old release, which ignores them; during the overlap an old API process
counts no requests for the availability SLI, so the hour of the deploy
reads a little low.

The release with reply buttons (R14-CHANNEL-BUTTONS, no migration;
`MessageDocument`, `InboundEventDocument` and `OutboundMessageDocument`
version 7) follows the enum rule below: the model tool `offer_choices` sits
behind the closed release gate `offer_choices_tool`, so the model is
offered the tool in every chat but no version lists it and no stored tool
call names it; the reply keeps the options it offered (`choices`). The
next release opens the gate. The new fields (`choices` of a reply and of
an outbound message, `context_note` of a customer message) are unknown to
the old release, which ignores them: an old worker sends a reply with
options as its text alone, which already ends with their question, and
shows no story line. A Telegram bot is asked for `callback_query` updates
the first time a new instance sends it a keyboard (`setWebhook` with the
same address and secret); an old instance ignores a tap, so a customer who
taps during the overlap (or after a rollback) gets no answer to it and
types instead. Nothing needs cleaning after a rollback.

The release with the append-only audit trail (R13-AUDIT-TRAIL, migration
1193, `AuditLogEntryDocument` version 6, `PlatformAlertStateDocument`
version 6) changes what the database lets the application do with
`audit_log_entries`: a trigger refuses every UPDATE and DELETE, and the
application's role loses DELETE, TRUNCATE and UPDATE on every column but
the three the previous release's upsert names. Both releases only insert
audit entries, so both keep working during the overlap and after a
rollback, with two differences while an old instance serves: a repeated
view the old release counts on the entry itself is skipped by the trigger
(no error, the count does not grow), and an entry the old release writes
joins no hash chain (it has no chain fields; the check walks chains only,
and the trigger still keeps it unchanged). The new fields (an entry's
`security_event`, `chain_key`, `chain_position`, `prev_hash`,
`entry_hash`) are unknown to the old release, which ignores them; the new
security events ride on actions it reads (`login`, `session_revoked`,
`update`). The four new alert codes (`bulk_personal_data`,
`tenant_hopping`, `failed_sign_in_checks`, `audit_chain_broken`) are
written only by the `platform_alerts` job and read by key, so an old
instance never reads one. The new collections (`audit_view_counts`,
`audit_chain_checkpoints`, `audit_chain_heads`, `audit_chain_statuses`)
are unknown to the old release; it writes no chained entry, so a chain's
head stays right across a rollback and the next deploy.
`audit_log_entries` is append-only, so `migrate-documents` and the data
tasks leave it alone (older versions upcast on read), and its four new
lookup columns stay empty for older rows (they are in no chain). A rollback
keeps the trigger and the privileges: nothing in the previous release
needs more. Old entries leave only through `workshop purge-audit-log`
and, since 1250, the daily `purge_expired_audit_log` job, which removes
only entries past 1,095 days
(docs/operations/runbooks/audit-chain-broken.md); the database's
`workshop.purge_audit_chain` refuses a cutoff younger than 365 days.

Two contract steps follow, each in a later migration: the release after
this one (when no instance runs the upsert any more) revokes UPDATE on
`audit_log_entries (business_id, document, updated_at)` from the
application's role, so only the trigger's refusal is left as a second
line; and W18-DB-ROLES-PASSKEYS, which gives the application a role of
its own, makes a dedicated role own `workshop.purge_audit_chain` (the
trigger lets only the function's owner delete) and revokes EXECUTE on it
from the application's role. Until then the application's role owns the
function and may call it, within the 365-day floor.

The release with deposits (W19-DEPOSITS, migration 1190;
`BookingDocument` version 6, `MessageDocument` version 8,
`AssistantVersionDocument` version 9) follows the enum rule below with
two closed release gates. `booking_deposits` covers the booking status
`pending_deposit`: until it opens, a booking held for its deposit is
stored as `pending` with its deposit waiting (`deposit_status`
`awaiting`), and the cabinet shows the deposit chip on it.
`send_payment_link_tool` covers the model tool `send_payment_link`: the
model is offered it in every chat of a version that books or takes
requests, but no version lists it and no stored tool call names it; the
reply keeps the payment line the platform wrote. The next release opens
both gates. The new fields (a booking's `deposit` and `deposit_status`)
and the new collections (`deposit_settings`, `deposit_requests`) are
unknown to the old release, which ignores them: during the overlap an old
instance asks no deposit, a booking an old instance saves drops its
deposit fields (the deposit request keeps them; "Paid" or the sweep
writes them back), and a booking an old instance cancels leaves its
deposit to the new `sweep_deposits` job, which runs only on new workers:
it settles a paid deposit (a refund due within the owner's cutoff, kept
after it) and ends an unpaid one when its hold runs out. After a
rollback, the deposits already asked stay in `deposit_requests`, unread;
settle the paid ones in the merchant account; nothing needs cleaning.
A payment is confirmed by hand ("Paid" in the cabinet): no merchant
webhook is read.

The release with the provider circuits (W20-SEND-BULKHEADS;
`QueuedJobDocument` version 4, `WorkerHeartbeatDocument` version 2) adds
the worker lane `ops` for the platform alerts behind the closed release
gate `ops_lane`: no job is queued in it yet, and the alerts keep the
outbound lane. Environment variables survive a rollback, and the release
before this one refuses an unknown lane in `WORKER_LANES` and
`WORKER_LANE_CONCURRENCY` at startup, so neither names `ops` in this
release (`render.yaml`, `.env.example`; `tests/platform/test_worker_roles.py`
checks it). The release that opens the gate ("The release that opens
the gates" below) adds `ops` to the customer worker's `WORKER_LANES`; this
release already reads it, so a rollback from that one starts. GET
/v1/admin/system lists the `ops` lane only once the gate is open, so the
previous cabinet never meets it, and the new cabinet reads an absent
`circuits` as none.

The release with recording consent and call memory (W20-CALL-CONSENT, no
migration; `CallDocument` version 4, `MessageDocument` version 9,
`AssistantVersionDocument` version 10, `PlatformAlertStateDocument`
version 7 for the `voice_health` code) follows the enum rule below: the
model tool `decline_recording` sits behind the closed release gate
`decline_recording_tool`, so the voice agent is offered it but no version
lists it and no stored tool call names it (the decline itself is read from
the voice platform's post-call report). The next release opens the gate.
The new fields (a call's `recording_declined`, a version's
`voice_agent_revision`) are unknown to the old release, which ignores
them: during the overlap a post-call report an old worker processes keeps
its recording and full transcript, and its raw report stays in the inbox,
even when the caller declined (the business's `recording_retention_days`
removes the call's, the inbox purge after 30 days the report); a version an old instance publishes drops its revision, so the new
`resync_voice_agents` job sets its agent up once more (harmless; it only
touches businesses that answer calls now: live, a plan with voice, the
phone line connected). The new
queued job `discard_call_recording` is queued only by new workers; one an
old worker claims during the overlap goes DEAD with `no_handler`: retry it
from the dead letters on the system page once the deploy is done. The periodic job runs on new
workers only. The alert code `voice_health` is written only by the
`platform_alerts` job and read by key. After a rollback nothing needs
cleaning: declined calls keep no recording (the discard already ran) and
their redacted transcripts, which the old release shows as they are.

The release with rented phone numbers (W21-PHONE-NUMBERS, migration 1213;
new collections `phone_numbers` and `phone_number_requests`, nothing
upcast) follows the enum rule below with one closed release gate,
`phone_number_rental`, over the usage kind and the invoice kind
`number_rental`. Until it opens the hourly `bill_phone_number_rentals` job
records no rental month and issues no rental invoice: a number taken in
the cabinet (only when `PHONE_NUMBER_PROVIDER` is set) is rented and
answers, and the platform carries its cost. The next release opens the
gate and the job catches up month by month from each number's
`billed_until`, judging each month by the subscription at its start (a
month that began in the trial stays on the platform). Renting itself is
not gated: it works as soon as `PHONE_NUMBER_PROVIDER` is set. The old release ignores both collections: during the
overlap an old instance shows no "Get a number", and a phone channel an old
instance turns off does not give its rented number back: the number stays
ACTIVE (no month is billed while the gate is closed) and the phone card
still shows it, so the owner disconnects the channel again, or support
does, before the next release opens the gate. After a
rollback the rented numbers stay with the carrier and keep answering;
release them from the carrier's console if the rollback is final.

The release with session rotation tickets (`UserSessionDocument`
version 4: four optional fields, `rotation_ticket_hash`,
`rotation_ticket_expires_at`, `rotation_proven_at` and `rotated_at`, no
upcaster) changes `POST /v1/auth/session/rotate`: it now needs the
one-time `rotation_ticket` of the proof's answer. While an old cabinet
runs against the new API its rotation call has no ticket and is refused,
so a step-up that raised a session leaves it one factor and the person
confirms again once the new cabinet loads (nothing is lost; the old token
never gains two factors). A version-3 session row reads as a session with
no ticket. In the same release the booking page's credential is a
version-3 token an older release cannot read: actions on a page opened on
the new release can say the link does not work until the rollout ends,
and reopening the link fixes it. After a rollback the old release ignores
the four fields; a session the new release wound down ends at its stored
end as before.

**The release that opens the gates.** The first release after
launch-2026-11-05 (`d08190a4`, the snapshot in
`tests/storage/release_enums.json`) opens all thirteen release gates:
`subscription_pause`, `offer_choices_tool`, `booking_deposits`,
`send_payment_link_tool`, `ops_lane`, `protect_data_step`,
`decline_recording_tool`, `stripe_payments`, `phone_number_rental`,
`instagram_comment_replies`, `missed_call_callback`, `status_payments` and
`send_call_transcript`. launch-2026-11-05 reads every value they cover, so
a rolling deploy and a rollback to it lose no document; but it writes none
of them, so after a rollback the work that would write one fails until
this release is back (a pause due to start: call off scheduled pauses
first, as the pause paragraph above says; a Stripe charge's retry). Once
the snapshot names that release, a gate whose values it reads may not stay
closed (`test_a_closed_gate_covers_only_values_the_last_release_lacks`),
so they open together. The release after this one deletes them. Around the
deploy:

- **Before the deploy: the ops lane.** The platform alerts, the
  critical-clients digest and the spend-limit notices are now queued in
  the lane `ops`, and only a worker that names it serves it. The live
  `workshop-worker` keeps its own values (the Blueprint sync does not
  reach it): set `WORKER_LANES=inbound,outbound,ops` and `DB_POOL_SIZE=15`
  there and restart it first. launch-2026-11-05 already accepts `ops`, so
  this is safe before the deploy and after a rollback. Without it those
  jobs wait in the queue and nothing reports it (only `worker_down` goes
  out directly). The connection budget becomes 100 of basic-1gb's 100
  (docs/operations/capacity.md).
- **Stripe.** Owners in the EU, the US and Israel pay through Stripe
  whenever `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` are set. Merge
  and deploy this release only once Stripe reports `charges_enabled`,
  Smart Retries are off, a payment whose retries all fail leaves the
  subscription and the invoice past due, and the payment check of
  docs/LAUNCH.md 4.7.2 passed (on test keys, which needs a separate stand)
  or is set for the first minutes after the deploy (with a live card), and
  not before 2026-11-22, the day the published DPA names for Stripe.
  Stripe's Customer portal is not used and needs no configuration, and
  Stripe's failed-payment e-mails to customers are switched off (the
  platform writes those; whether to keep Stripe's trial, renewal and
  expiring-card reminders, which the platform does not send, is the
  owner's call: docs/LAUNCH.md 4.7.2). Once it runs, the only switch is
  unsetting `STRIPE_SECRET_KEY`.
  Stripe's webhooks then answer 403, and the platform can neither read nor
  cancel the Stripe subscriptions already running, which Stripe keeps
  charging: cancel them in Stripe's Dashboard, or set the key again within
  three days, while Stripe still resends the events.
- **The seasonal pause** changes nothing until `SUBSCRIPTION_PAUSE_ENABLED`
  is set: set it once this release serves everywhere.
- **The rest writes when its feature is used:** a booking held for its
  deposit is `pending_deposit`; stored messages keep the tool calls
  `offer_choices`, `send_payment_link`, `decline_recording` and
  `send_call_transcript` (an `offer_choices` result backs no value of a
  later reply); a callback request is a missed call `callback_requested`;
  Instagram comments that name a keyword are answered; each month of a
  rented number is billed, catching up from `billed_until`; the status
  page records payments days and an admin may announce payments. With
  production's configuration at the deploy (no phone line, no Meta keys,
  no rented number, one demo business) most of these write nothing yet.
  `protect_data` is accepted among the skipped setup steps, but nothing
  writes it.
- **The visual baselines stay as they are.** The demo restaurant's
  billing page now shows the pause card and the admin system page lists
  the `ops` lane, but both sit below the first screen the pictures take:
  `npm run e2e:visual:update` in the pinned browser image (web/README.md,
  "Visual tests and the review gate") finds no picture that differs. The
  demo asks no deposit, so none of its bookings is `pending_deposit`.

The storage layer makes the second part mechanical
(`app/adapters/storage/persisted_document_codec.py`): documents are
validated strictly everywhere they are built and written, carry their
`schema_version`, and on the storage read path unknown fields are ignored
(`extra="ignore"`, nested objects included) and older versions run through
the upcasters of `app/adapters/storage/document_upgrades.py`. What the code
cannot do for you are the rules below.

## Changing a stored document: expand, then contract

Never change a stored shape in a way the previous release cannot read.
Spread a breaking change over releases:

1. **Expand** — add the new field as optional (with a default). Bump the
   document's version (`schema_version: SchemaVersion = SchemaVersion("N+1")`
   on the model) and run `uv run python -m tests.storage.document_evolution.refresh`:
   it records the new shape and writes the golden fixture
   `tests/storage/golden/<collection>/v<N+1>.json`. The previous release
   ignores the new field; old rows read with the default.
2. **Backfill** — write the field for old rows: an upcaster (version N →
   N+1, a pure function of the stored JSON) fills it on read, and the
   collection's data task rewrites the rows once the release is fully
   deployed (`migrate_documents:<collection>`, "Data tasks after a
   deploy").
3. **Require** — only in a later release, once no instance of the expand
   release or older is left and the backfill ran, make the field required.

Rules that follow from it:

- **Never rename or remove a field in one release.** Add the new name
  (expand), write both or upcast, switch the readers, and drop the old
  name in a later release with an upcaster that maps it.
- **Enum values one release ahead:** a release may write a new value
  only if the release before it already reads it. Add the value behind a
  closed gate in `app/utilities/storage/release_gates.py` (storage refuses
  to write it; writers ask `is_gate_open`), open the gate in the next
  release, delete it in the one after.
  `tests/architecture_policy/test_enum_values_are_known_one_release_ahead.py`
  compares every stored enum with the snapshot of the last release
  (`tests/storage/release_enums.json`) and fails on a new value no closed
  gate covers; a field that is its document's key (alert codes) is exempt
  because a release reads only the keys it knows. When a release reaches
  production, record its snapshot:
  `uv run python -m tests.storage.document_evolution.record_release_enums
  $(git rev-parse origin/release) <release name>`.
- **Types:** never change the type of a field in place (string → object,
  integer → string); add a new field instead. Lookup fields
  (`app/utilities/storage/document_lookup_catalog.py`) have typed columns
  (generated up to 1114, trigger-filled from 1122): a new type would make
  writes fail.
- **Required fields** start optional; a required field without a default
  needs an upcaster for old rows from the release that introduces it.
- **Nested objects** follow the same rules: their shapes are part of the
  document's snapshot.
- **Every shape change bumps the version.** The snapshot test
  (`tests/architecture_policy/test_document_evolution.py`) fails on a
  shape change without a bump or without a golden fixture of the new
  version; every golden fixture must still load, and after its upcasters
  nothing of the old shape may be left over.
- **Golden fixtures are history.** Never edit one; delete the fixtures of a
  version only together with its upcaster, after `migrate-documents` ran
  in every environment.

### `workshop migrate-documents`

```
workshop migrate-documents                    # every collection
workshop migrate-documents --collection bookings --batch 500
workshop migrate-documents --dry-run          # only count
```

Rewrites rows of older versions in the current shape, platform-wide (row
level security bypassed), in transactions of `--batch` rows. A row is
written only if nobody changed it since it was read, rows of the current
version are never touched, and rows of a newer version (a rollback in
progress) are left alone — running it again is harmless. It reports, per
collection, outdated, upgraded, newer, changed-meanwhile and failed rows
(with the first failing keys) and exits with 1 if any row failed.

The batch worker does this by itself after every deploy (see "Data tasks
after a deploy"); run it by hand from the API's Render Shell only to hurry
it, **after** the release is fully deployed and you do not intend to roll
back. Never run it in `preDeployCommand`.

## Data tasks after a deploy

What used to be manual steps after a deploy runs by itself: the
`data_tasks` registry (`app/registries/maintenance/data_task_registry.py`)
holds one task per collection whose documents have a version above 1 (the
`migrate-documents` rewrite to that version) and one per trigger-kept
lookup column added to a table that already held rows (the
`backfill-lookup` fill, declared in
`app/registries/maintenance/lookup_backfills.py`;
`tests/architecture_policy/test_lookup_columns_are_backfilled.py` fails
on an undeclared one). Their progress is stored in `data_task_states`
(migration 1164).

- **Who runs them.** The batch worker's job `run_data_tasks` (every 5
  minutes, one process at a time under an advisory lock) walks every open
  task in keyset batches of 5,000 rows, one short transaction per batch,
  and stores the position after each, so a restart goes on where it
  stopped. A run starts no batch after 4 minutes.
- **When.** Only once no worker of another release has beaten for 15
  minutes (`worker_heartbeats`): while the previous release still runs it
  would write the old shape again. After a rollback the same wait applies
  the other way round.
- **Failures.** A batch that fails as a whole is retried on the next run
  (the card shows the error). Rows a migration cannot upgrade leave the
  task `failed` with their keys; a new release walks it again, or a
  platform admin retries it (audited).
- **Where to look.** The admin system page's data-task card (progress
  against the table's estimated rows, failures, retry), `checks.data_tasks`
  of `GET /readyz` (open, failed and stalled counts; it never makes an
  instance not ready) and the alert `BACKFILL_STALLED` when a task is not
  done a day after it became due (runbook
  `docs/operations/runbooks/stalled-data-task.md`).
- **Lists.** The customer and knowledge lists say "still indexing" while
  a task that fills what they page by is open; they may miss older rows
  until it is done.
- **The next release waits.** The promotion to production
  (`.github/workflows/deploy-smoke.yml`) runs `scripts/check_data_tasks.sh` against
  production and refuses while any task is open, so a release that stops
  reading the old shape never lands before the rewrite finished. Re-run the
  promote job once the card shows every task done.

`workshop migrate-documents` and `workshop backfill-lookup` stay for a
manual run (they do the same work and are idempotent with the tasks).

## Changing the SQL schema

The same expand and contract, for tables and columns:

- Add tables, columns (nullable or with a default) and indexes; never drop
  or rename what the running release uses. Drop it in a later release.
- Migrations are forward-only and run in one transaction each, or
  statement by statement in a `-- workshop:no-transaction` file
  (`migrations/README.md`); a rollback of the code does not roll back the
  schema, so the previous release must work with the new schema.
- Migrations are online-safe: they run while the previous release writes,
  so nothing may hold a busy table for longer than a moment. No stored
  generated column, index built without `CONCURRENTLY`, unbatched
  `UPDATE`/`DELETE`, type change or validated constraint on an existing
  table (`tests/storage/test_migration_safety.py` lints every new file).
  A lookup field on an existing table is a nullable column filled by a
  BEFORE INSERT/UPDATE trigger, backfilled after the deploy by its data
  task (declare it in `app/registries/maintenance/lookup_backfills.py`),
  then indexed CONCURRENTLY in a later file.
- Every statement of `workshop migrate` waits at most 5 s for a lock and a
  file that timed out is tried again, five times in all, with growing
  jittered pauses. When the deploy still fails on it ("could not obtain
  lock"), something held the table: look for long transactions
  (`select pid, state, xact_start, query from pg_stat_activity where
  xact_start < now() - interval '1 minute'`), end them or wait for a
  quieter moment, and redeploy. Nothing of a failed file is recorded, and
  a half-built concurrent index is dropped and built again next time.

### Rehearsing the pending migrations

```
uv run python -m scripts.migration_rehearsal                       # full: 500 businesses, 2,000,000 messages
uv run python -m scripts.migration_rehearsal --scale small --report rehearsal.json
uv run python -m scripts.migration_rehearsal --messages 500000 --businesses 100 --budget-seconds 120
```

Before a release that adds migrations, the rehearsal applies on a scratch
Postgres (the local `postgres` binaries, `POSTGRES_BIN_DIRECTORY`, as the
storage tests use)
every file production's `release` branch already has, fills the biggest
tables with a production-sized synthetic dataset (`--scale full`, the
default, follows `docs/operations/capacity.md`; `medium` and `small` are a
tenth and a hundredth; `--messages` and `--businesses` set it exactly),
and then times each pending file alone. A file that fails or takes longer
than `--budget-seconds` (300) fails the run (exit 1); without a Postgres it
exits 2. It prints the table as Markdown; `--report` also writes it as
JSON. Without the `release` ref (a fork, a shallow clone) the newest
three files count as pending (`--base-ref` names another commit). The weekly
perf workflow runs it (`migrations` job, `.github/workflows/perf.yml`) and
puts the table in the run's summary; run it by hand for a migration that
rewrites or indexes a big table.

### `workshop backfill-lookup`

```
workshop backfill-lookup                                   # every column
workshop backfill-lookup --collection contacts --field last_seen_at --batch 5000
workshop backfill-lookup --dry-run                         # only count
```

Fills trigger-filled lookup columns of rows written before their
migration: platform-wide, in primary-key order, one short transaction per
batch (`--lock-timeout`, 5 s, and retries), only rows whose column is empty
and whose document holds the field. Idempotent and resumable; it prints,
per column, the rows it filled (with `--dry-run`, the rows left). Run it from the API's Render Shell or
as a one-off job **after** the deploy that added the columns, never in
`preDeployCommand`.

## Staged rollouts: feature flags

A risky change can ship dark behind a flag of the registry
(`app/utilities/feature_flags/feature_flag_catalog.py`), which the code
asks per business at request time (`FeatureFlagGateContract`). No code
path reads a flag yet: the registry's only flag, `release_canary`, guards
nothing and exists to check a rollout through
`GET /v1/admin/feature-flags/release_canary/businesses/{business_id}`
before a change leans on a flag of its own. A read is one keyed read of
the `feature_flags`
collection, so a change holds at the next request of every process and a
flag never set is off. A flag holds for a business when it is on and the
business is on its inclusion list, or it is not excluded and its bucket
(a stable hash of the flag and the business, 0-99) is below the rollout
percentage.

A SUPER platform admin sets a flag after a recent sign-in, with a reason
(`PUT /v1/admin/feature-flags/{flag_name}`; `GET /v1/admin/feature-flags`
lists them and `GET .../businesses/{business_id}` says why one holds or
not, for any admin who sees operations). Every change is on the platform's
audit log (`feature_flag`). The usual order: the pilot businesses on the
inclusion list, then 5, 25 and 100 percent, a day apart, watching the
error budgets (`docs/operations/slo.md`); switching the flag off is the
rollback, faster than a deploy. Remove the flag and its branch in the
release after it reached 100 percent.

## Rollback

When the production smoke test fails, errors climb in Sentry, or owners
report a broken flow right after a deploy:

1. **Roll back every service to the same commit, in one command:**

   ```bash
   export RENDER_API_KEY=...                # Render → Account settings → API keys
   uv run python -m scripts.rollback <good-commit>           # the plan: each service's deploy
   uv run python -m scripts.rollback <good-commit> --apply   # roll them all back
   ```

   `scripts/rollback.py` takes the services that deploy `release` from
   `render.yaml` (API, worker, batch worker, cabinet, then the backup cron:
   the API first, the cabinet after the workers, the cron that no customer
   reaches at the end), finds each one's last live deploy of that
   commit and rolls it back through the Render API; it changes nothing
   when one service never ran that commit, and stops at the first refusal
   (`tests/platform/test_rollback_script.py`). It looks every one of those
   services up by name before it prints its plan, and a name Render does
   not list ends it there with an uncaught `LookupError` ("Render has no
   service named ..."): no plan, nothing rolled back. For that reason the
   first production launch created `workshop-backup` before its backup
   variables were known and suspended it ("Setting the roles up" above);
   with all five services in place the plan of 2026-11-15 named a deploy
   for each. By hand (the only way while a service is missing), the same:
   Render → each service → Events → the last good deploy → Rollback, in
   that order.
2. **Stop the bad commit from coming back.** Move `release` to the good
   commit, the only force push ever made to it: add "Repository admin" to
   the bypass of `release`'s ruleset, `git push --force-with-lease origin
   <good-commit>:release`, remove the bypass. Render then deploys that
   commit, so the services stay on it. Should Render have switched a
   service's auto-deploy off with the rollback, switch it on again
   (service → Settings → Auto-Deploy), or the next promotion will not
   reach it; the first rollback drill records whether it does.
3. **Check.** Run the smoke workflow by hand (Actions → Deploy smoke test →
   Run workflow → production) and look at Sentry.
4. **Data.** Documents the bad release wrote stay and are read tolerantly
   by the good one (unknown fields ignored). Do not run
   `migrate-documents` until the fix is out. SQL migrations stay applied;
   if one must be undone, write a new migration.
5. **Fix forward** on `main`; staging and the smoke test promote the fix
   to `release` as usual.

Staging rolls back the same way (without step 2: it follows `main`).

### Rolling back past 1200

The release before migration 1200 runs on the migrated database as it
is: it connects as the migration role, which joined `workshop_platform`,
so it reads and writes every row, and its queries keep filtering by
business. The database's own isolation of its scopes is gone until the
old policies are back. To give them back, once the rollback above is
done (no release with 1200 runs any more), connect as the migration role
(on Render by one of the ways of "Setting the roles up": the database
accepts no connection from outside) and run:

```sql
select workshop.revert_tenant_and_platform_roles();
```

It restores every table's `business_isolation` policy (business id or
`app.bypass_rls`), takes the groups' privileges away and removes the
record of 1200, so the next deploy of a release with 1200 applies it
again. The groups, the login roles and the two addresses stay; the old
release ignores them, and the migration role stays in
`workshop_platform`, which no policy names any more.
