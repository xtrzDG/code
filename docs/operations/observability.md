# Metrics, traces and logs

How the platform shows what it is doing: Prometheus metrics for graphs and
alerts, OpenTelemetry traces to follow one customer message from its
webhook to the reply, and log lines that carry the same ids. The service
levels these feed are in `docs/operations/slo.md`; the dashboards are in
`ops/grafana/`.

Everything here is off until it is configured, and nothing here carries
personal data: labels and span attributes hold route templates, channels,
lanes, providers, models, job names, tables and status codes, never ids of
people, texts, phone numbers, URLs with queries or statement parameters.

## Metrics (Prometheus)

| Where | How to read it |
| --- | --- |
| API | `GET /metrics` with `Authorization: Bearer <METRICS_TOKEN>`; 401 without the token, 404 while `METRICS_TOKEN` is not set |
| Worker | `http://<worker>:<WORKER_METRICS_PORT>/metrics` with the same token (needs both variables) |

Several uvicorn processes in one API instance (`WEB_CONCURRENCY` > 1) keep
their series in files under `PROMETHEUS_MULTIPROC_DIR` (`workshop api`
sets it and empties it at start), and `/metrics` adds them up; gauges then
take the sum (connections in use) or the worst value (circuit state) of
the processes alive.

The series:

| Series | Labels | What it shows |
| --- | --- | --- |
| `workshop_http_request_duration_seconds` | `method`, `route` (template), `status_class` | every answered request and its time; the 5xx share is the availability SLI |
| `workshop_rate_limit_rejections_total` | `route` | requests refused with 429 |
| `workshop_webhook_messages_total` | `channel`, `outcome` (`received`, `queued`, `duplicate`) | customer messages the webhooks brought |
| `workshop_job_pickup_delay_seconds` | `lane` | how long due jobs waited for a worker |
| `workshop_queue_due_jobs`, `workshop_queue_oldest_wait_seconds` | `lane` | the queue right now (read from the database at scrape time, the same on every instance) |
| `workshop_dead_jobs` | `job` | dead letters now; `workshop_jobs_died_total` counts the deaths |
| `workshop_answer_latency_seconds` | `channel` | from a customer's first unanswered message to the stored reply |
| `workshop_outbound_attempts_total` | `provider`, `outcome` (`delivered`, `retry`, `dead`) | outbox sends; failures by provider |
| `workshop_llm_call_duration_seconds` | `provider`, `model`, `outcome` (`ok`, `error`, `refused`) | model calls and their time |
| `workshop_llm_tokens_total` | `provider`, `model`, `direction` | tokens of successful calls |
| `workshop_db_pool_connections_in_use`, `workshop_db_pool_wait_seconds` | | pool saturation and the waits for a connection |
| `workshop_circuit_breaker_state` | `circuit` | 0 closed, 1 half-open, 2 open |
| `workshop_gc_pause_seconds` | `generation` (`0`, `1`, `2`) | every garbage collection of the process after warm-up and how long it stopped every thread; generation 2 walks the whole heap |
| `workshop_gc_frozen_objects` | | objects of the startup heap frozen after warm-up (`GC_FREEZE_AFTER_WARMUP`); 0 while not frozen, and across the processes of an instance the lowest (`docs/operations/capacity.md`, "Garbage collection") |

The API also reports its process (CPU, memory, file descriptors) when it
runs one uvicorn process.

**On Render.** The API's `/metrics` is public behind the token. Render's
background workers accept no inbound traffic, so their port is reachable
only when the worker runs as a private service or next to an agent; the
queue series are on the API's `/metrics` too, so the queue can always be
graphed. Scrape with Grafana Alloy or Prometheus (EU region) every 15-30 s.

**Dashboards.** `ops/grafana/workshop-service.json` graphs every series
above in one dashboard (HTTP, webhooks and the queue, answers and models,
outbound sends, the database pool and the circuit breakers) and the burn
rates of both error budgets; `ops/grafana/README.md` says how to import it.

## Service level rows (`record_sli`)

The SLOs of `docs/operations/slo.md` are counted in the database rather
than in Prometheus, so every instance, the error budget card and the
alerts read the same figures (migration 1163):

- Each API process counts the requests it answers (not `/healthz`,
  `/readyz` or `/metrics`) and those answered with a 5xx, per five-minute
  slot, and adds them to `service_level_slots` every 15 s and at shutdown;
  a failed write keeps the counts for the next one.
- The `record_sli` job (every 5 min, once across workers) judges the
  customer messages of each slot once the 60 s deadline has passed: a
  message answered or handed off within 60 s of arriving is good. After
  each full hour it writes a `service_level_hours` row: messages and those
  in time, the reply p95 from `messages.reply_latency_ms`, API requests and
  server errors. A first run starts with the previous hour; a stopped job
  catches up at most one day.
- Slots are kept 35 days, hour rows 90 days.
- `/admin/system` shows the error budget of the last 28 days per objective
  and the last hour's burn rate (`GET /v1/admin/system/error-budget`), and
  the four burn-rate alerts read the slots.

## Traces (OpenTelemetry and Sentry)

With `OTEL_EXPORTER_OTLP_ENDPOINT` (an OTLP/HTTP collector, EU region;
`OTEL_EXPORTER_OTLP_HEADERS` carries its key) every process sends spans:

- each HTTP request (`GET /v1/businesses/{business_id}/bookings`), which
  continues the caller's trace when it sent a `traceparent`;
- each queued job (`job process_inbound_message`), which continues the
  trace of the request or job that queued it;
- each database statement (`SELECT conversations`: the operation and the
  table, never the parameters or the text);
- each call to a provider's HTTP API (method and host) and each model call
  (provider, model, tokens).

`OTEL_TRACES_SAMPLE_RATE` (0.1) is the share of traces started here that
are kept; a trace continued from elsewhere keeps its decision.
`OTEL_SERVICE_NAME` names the process (`workshop-api` or
`workshop-worker` by default).

Sentry keeps its own sampled performance traces (`SENTRY_TRACES_SAMPLE_RATE`)
and now records the database statements and outgoing HTTP calls inside
them the same way. Trace headers are never sent to providers.

The cabinet sends Sentry errors only, never traces: Sentry 11 streams a
traced request's spans (its address and query, the visitor's IP address,
headers, cookies, raw error texts) without passing them to `beforeSend`,
so `web/src/lib/monitoring/options.ts` sets no sample rate and turns off
the collection of personal data (`dataCollection`), and
`web/src/instrumentation.ts` drops `SENTRY_TRACES_SAMPLE_RATE` before
Sentry starts (Sentry would read a rate from it and trace after all). The
API decides which of the cabinet's calls it traces, unless the request to
the cabinet carried a trace decision (a `sentry-trace` header ending in
`-1` or `-0`): the cabinet passes that on, and the API's sampler keeps it.

### Cabinet source maps

The cabinet's errors reach Sentry minified unless Sentry has the build's
source maps. On every push to `main`, CI uploads them when the repository
has the `SENTRY_AUTH_TOKEN` secret (an organization token that may upload
releases) and the `SENTRY_ORG` and `SENTRY_PROJECT` variables: the web job
builds the cabinet again with them, and `web/next.config.ts` then wraps the
config with Sentry's build plugin (`web/src/lib/monitoring/sourceMaps.ts`).
The plugin uploads the browser and server maps for the release named after
the commit (`APP_RELEASE`, the release the cabinet reports) and deletes them
from the build, so they are never served. A failed upload leaves a warning,
not a failed build. Without the token the step does nothing and every build
is unchanged: no plugin, no added instrumentation, no route list in the
bundle.

Sentry finds the maps through the debug id the plugin writes into each
built file, so they apply to the bundles of that CI build. Render builds
the cabinet's image itself (`web/Dockerfile`) without the token, so its
files carry no debug ids and their stack traces stay minified. To get
readable production stack traces, give that image build the same three
values (Docker build arguments of `web/Dockerfile`) so it uploads its own
maps, or deploy the image CI builds.

## One id from the webhook to the reply

The request id (`X-Request-ID`) and the trace id travel together:

1. The webhook's request binds both; every log line of the request has
   `request_id` and `trace_id`.
2. A job queued during the request keeps them (`request_id` and
   `trace_parent` on the job), and the worker binds them again when it runs
   the job, so its log lines and spans name the same ids.
3. The model call's entry in the quality journal (Langfuse) carries both in
   its metadata (`request_id` and `trace_id` under
   `langfuse.trace.metadata.*` and `langfuse.observation.metadata.*`). The
   entry is a trace of its own: Langfuse's trace id is not the request's
   `trace_id`, so search the journal by the metadata.
4. The reply's `deliver_outbound` job is queued by that job, so the send
   keeps them too.

To follow one message: find its webhook in the logs (`request_id`), then
search the logs for that id, or open the trace by `trace_id`.

## Quality journal (Langfuse over OpenTelemetry)

Every model call is buffered as one OpenTelemetry span and the
`flush_llm_traces` job (and a background thread of the API) sends the
buffer to Langfuse: OTLP/HTTP with a JSON `ExportTraceServiceRequest` to
`POST {LANGFUSE_HOST}/api/public/otel/v1/traces`, basic auth with the
project's public and secret key and the `x-langfuse-ingestion-version: 4`
header (real-time ingestion). Langfuse retired the batch endpoint
`/api/public/ingestion` the journal used before.

- One call is one trace with one root span of observation type
  `generation` (`langfuse.observation.type`), named `assistant_reply`
  (`langfuse.trace.name`). The trace id is the call's UUID without dashes;
  the span id is derived from it.
- The span carries the model (`langfuse.observation.model.name`), the
  tokens (`langfuse.observation.usage_details`: input, output, total), the
  level (`DEFAULT`, or `ERROR` with the error's class name as
  `langfuse.observation.status_message` and OTLP status code 2), and as
  metadata the effort, offered and called tools, stop reason and duration.
- Trace metadata (`langfuse.trace.metadata.*`) names the model, the
  business, contact and conversation, the request id and trace id; the
  conversation is the session (`langfuse.session.id`), which erasure finds
  traces by.
- Texts (`langfuse.observation.input`/`output`) go only with
  `LANGFUSE_CAPTURE_CONTENT=true`, never with card, security code, IBAN or
  ID numbers, and without phone numbers and e-mail addresses unless
  `LANGFUSE_RAW_TEXT=true`. No user id is sent.
- Delivery problems are logged and the batch is dropped; a reply never
  waits for or fails because of the journal.

## Logs

`LOG_FORMAT=json` (production): one JSON object per line with `request_id`,
`trace_id`, `business_id`, `conversation_id`, `channel`, `job_name`,
`job_id`. Render keeps logs for a short time only, so production logs go
to an EU log store through a log drain (below). Each line's message,
traceback and text line fields lose credentials (`Bearer`/`Basic`
credentials, `sk_`/`rk_` keys, `whsec_` secrets, the secret part of a
public API key, bot tokens, token query parameters), card numbers (Luhn),
security codes, IBANs and ID numbers
(`app/utilities/privacy/sensitive_numbers.py`), e-mail addresses, `+`
phone numbers and the bare 11 to 15 digit ids a channel gives a customer
(`app/utilities/observability/log_formatting.py`, `redact_log_text`;
`contact_log_masking.py`). Shorter bare digit runs (Telegram chat ids,
unix seconds) and context fields (ids) stay.

### Security and payment events

- Logger `app.security`, field `security_event`:
  `webhook_delivery_refused`, `authorization_denied`,
  `rate_limit_triggered`, `request_body_refused`,
  `request_deadline_exceeded` and `job_tenant_mismatch`, with the path
  template, `reason`, `client_network` (a /24 or /48, never the address)
  and, where it applies, `provider`, `method`, `status`; no tokens, ids of
  people or personal data. A 429 line is written at most once a minute
  per route and network (`app/utilities/observability/security_events.py`,
  `app/gateways/http/refusal_logging.py`).
- Logger `app.payments`: `payment_order_opened`, `payment_state_changed`
  and `payment_reconciliation_mismatch`, with ids, provider, purpose and
  statuses only, never card data or amounts.
- A burst of `webhook_delivery_refused` (a misconfigured secret after a
  rotation, or someone probing a webhook) is the platform alert
  `webhook_signature_failures` (`ops/alerts/`); worth an alert in the log
  store as well: any `job_tenant_mismatch`. Every log the platform writes
  is listed in `docs/security/log-inventory.md`.

### Render log drain to an EU log store (30 days, security 12 months)

1. Create a log source in an EU region of the log store (Better Stack
   Logs in Frankfurt, Grafana Cloud Logs in an EU stack, or Axiom EU) and
   copy its syslog endpoint and token.
2. In Render: Workspace settings -> Log Streams -> Add log stream, paste
   the endpoint (`host:port`) and the token. It applies to every service
   of the workspace (API, workers, cabinet, cron jobs).
3. In the log store set the retention of the source to 30 days and
   restrict access to the team; route the `app.security` and
   `app.payments` lines to a second stream kept 12 months, append-only
   (immutable retention), which the app's credentials cannot delete.
4. Check: open the store's live tail and call `GET /readyz`; the access
   line appears within a minute with its `request_id`.

Logs carry ids and route names, never message texts or contact details.
They still name businesses and conversations by id, so the log store is a
sub-processor: add it to the sub-processor registry
(`app/registries/legal/`) and announce it to owners 30 days ahead
(`send_subprocessor_notices`) before the drain goes live.
