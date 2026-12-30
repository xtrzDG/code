"""The variables the deployment files set, and how to read Render and Compose."""

import re

from tests.platform.environment_sources import read

# Deployment-only: read when the image starts (docker/entrypoint.sh runs
# uvicorn), not by the application. The Dockerfile, docker-compose.yml and
# render.yaml set them, so docs/dev/environment.md describes them and
# .env.example does not list them.
DEPLOYMENT_VARIABLES: frozenset[str] = frozenset(
    {
        # uvicorn --port; the Dockerfile sets 8000, Render sets it too.
        "PORT",
        # uvicorn --proxy-headers: address ranges of the trusted proxies.
        "FORWARDED_ALLOW_IPS",
    }
)

# Docker Compose interpolation only (docker-compose.yml), for a local run:
# published ports and the local database roles.
COMPOSE_VARIABLES: frozenset[str] = frozenset(
    {
        "API_PORT",
        "WEB_PORT",
        "POSTGRES_PASSWORD",
        "WORKSHOP_DB_USER",
        "WORKSHOP_DB_PASSWORD",
        "WORKSHOP_DB_NAME",
    }
)

# What every deployment of the backend (API and worker) sets: without them
# production refuses to start, keeps no data, cannot be reached by webhooks
# or cannot send owners back to the cabinet.
REQUIRED_BACKEND_VARIABLES: frozenset[str] = frozenset(
    {
        "APP_ENV",
        "APP_BASE_URL",
        "CABINET_BASE_URL",
        "CORS_ALLOWED_ORIGINS",
        "DATABASE_URL",
        "ENCRYPTION_KEY",
        "FORWARDED_ALLOW_IPS",
    }
)
REQUIRED_CABINET_VARIABLES: frozenset[str] = frozenset({"BACKEND_URL", "COOKIE_SECURE"})
# What production refuses to start without (`check_production_requirements`,
# docs/operations/go-live.md, "Production refuses to start") beyond the
# above: both Blueprints set each one, as a value or for the dashboard to ask.
PRODUCTION_REQUIRED_VARIABLES: frozenset[str] = frozenset(
    {
        "DATABASE_URL_TENANT",
        "DATABASE_URL_PLATFORM",
        "LLM_PROVIDER",
        "OPENAI_API_KEY",
        "TURNSTILE_SITE_KEY",
        "TURNSTILE_SECRET_KEY",
        "RECORDINGS_STORAGE",
        "RECORDINGS_S3_ENDPOINT_URL",
        "RECORDINGS_S3_REGION",
        "RECORDINGS_S3_BUCKET",
        "RECORDINGS_S3_ACCESS_KEY_ID",
        "RECORDINGS_S3_SECRET_ACCESS_KEY",
        "PLATFORM_DAILY_SPEND_BUDGET_USD",
        "SELLER_LEGAL_NAME",
        "SELLER_ADDRESS",
        "SELLER_COUNTRY_CODE",
        "SELLER_TIME_ZONE",
    }
)

# .env.example variables without a default value that the Render API may
# leave out; the Blueprint asks for every other one when it is created.
RENDER_OPTIONAL_VARIABLES: frozenset[str] = frozenset(
    {
        # The default follows LLM_PROVIDER (gpt-5-mini, claude-opus-5-5).
        "LLM_MODEL_ID",
        "LLM_JUDGE_MODEL_ID",
        # Call summaries use LLM_MODEL_ID when it is unset.
        "LLM_SUMMARY_MODEL_ID",
        # The default follows LLM_PROVIDER (the other provider's model).
        "LLM_FALLBACK_MODEL_ID",
        # The default follows LLM_PROVIDER (its cheap model; none: scripted).
        "LLM_VERIFIER_MODEL_ID",
        # Documents default to a second prompt with the first model.
        # Mail intake stays disabled without the relay configuration.
        "DOCUMENTS_VERIFICATION_MODEL",
        "DOCUMENTS_MAIL_DOMAIN",
        "DOCUMENTS_MAIL_SIGNING_KEY",
        # Development and tests only; refused in production.
        "OTP_LOG_CODES",
        # The default follows APP_ENV (json in production) and THREADPOOL_SIZE.
        "LOG_FORMAT",
        "DB_POOL_SIZE",
        # The default follows APP_ENV (true in production, which refuses false).
        "ADMIN_PASSKEY_REQUIRED",
        # Render sets RENDER and RENDER_GIT_COMMIT itself on every service;
        # APP_RELEASE names the build on other platforms.
        "RENDER",
        "RENDER_GIT_COMMIT",
        "APP_RELEASE",
        # Render's database is a direct connection, so LISTEN works on
        # DATABASE_URL; only a transaction pooler needs a second address.
        "LIVE_EVENTS_DATABASE_URL",
        # Each worker's role (its lanes); the API runs no lane.
        "WORKER_LANES",
        # Empty until a key rotation; then set in the env group
        # workshop-backend (docs/operations/backup-restore.md).
        "ENCRYPTION_KEYS",
        # Empty until a webhook secret is rotated; then the old value is set
        # in the env group workshop-backend for the switch-over and removed
        # again (docs/dev/environment.md).
        "ELEVENLABS_WEBHOOK_SECRET_PREVIOUS",
        # Private first-answer previews use an isolated line. Without these
        # settings the chat trial works and no test call is offered.
        "ELEVENLABS_PREVIEW_AGENT_ID",
        "ELEVENLABS_PREVIEW_PHONE_NUMBER_ID",
        "META_APP_SECRET_PREVIOUS",
        "FLITT_SECRET_KEY_PREVIOUS",
        "ZADARMA_API_SECRET_PREVIOUS",
        "TWILIO_AUTH_TOKEN_PREVIOUS",
        # Optional contacts of "Help and support"; set in the env group
        # workshop-backend when the team has them (docs/LAUNCH.md).
        "SUPPORT_WHATSAPP",
        "SUPPORT_TELEGRAM",
        "SUPPORT_EMAIL",
        # The landing page's demo businesses: created after the first deploy,
        # then set in the env group workshop-backend (docs/LAUNCH.md); until
        # then the hero shows an example conversation.
        "PUBLIC_DEMO_BUSINESS_IDS",
        # The restore drill runs in GitHub Actions (restore-drill.yml), never
        # on Render: production holds no private backup key.
        "BACKUP_AGE_IDENTITY",
        "RESTORE_CHECK_DATABASE_URL",
        # The image has the Postgres client on the PATH.
        "POSTGRES_CLIENT_BIN_DIRECTORY",
        # The spend guard: the cheaper model follows LLM_PROVIDER (its cheap
        # model).
        "SPEND_SOFT_LIMIT_MODEL_ID",
        # `workshop api` sets the directory of several uvicorn processes,
        # and each entry point names its process's traces (workshop-api,
        # workshop-worker) when no name is set.
        "PROMETHEUS_MULTIPROC_DIR",
        "OTEL_SERVICE_NAME",
        # Empty keeps Python's garbage collector thresholds, which measured
        # best (docs/operations/capacity.md, "Garbage collection").
        "GC_THRESHOLDS",
    }
)

# Read by the backup cron job (workshop-backup), which Render asks for them,
# and by the batch worker for the deletion ledger's copy in the bucket; the
# API and the customer worker never get the bucket's credentials.
BACKUP_JOB_VARIABLES: frozenset[str] = frozenset(
    {
        "BACKUP_S3_ENDPOINT_URL",
        "BACKUP_S3_REGION",
        "BACKUP_S3_BUCKET",
        "BACKUP_S3_ACCESS_KEY_ID",
        "BACKUP_S3_SECRET_ACCESS_KEY",
        "BACKUP_AGE_PUBLIC_KEY",
    }
)


def indentation(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def render_services(blueprint_path: str = "render.yaml") -> dict[str, set[str]]:
    """Variables of each Render service, those of its groups included."""

    blueprint: str = read(blueprint_path)
    groups_text, services_text = blueprint.split("\nservices:\n", 1)
    groups_text = groups_text.split("\nenvVarGroups:\n", 1)[1]
    groups: dict[str, set[str]] = {}
    for chunk in re.split(r"^  - name: ", groups_text, flags=re.MULTILINE)[1:]:
        group_name: str = chunk.split("\n", 1)[0].strip()
        groups[group_name] = set(re.findall(r"- key: ([A-Z0-9_]+)", chunk))

    services: dict[str, set[str]] = {}
    for chunk in re.split(r"^  - type: ", services_text, flags=re.MULTILINE)[1:]:
        name_match = re.search(r"^    name: (\S+)$", chunk, re.MULTILINE)
        assert name_match is not None
        variables: set[str] = set(re.findall(r"- key: ([A-Z0-9_]+)", chunk))
        for group_name in re.findall(r"- fromGroup: (\S+)", chunk):
            variables |= groups[group_name]
        services[name_match.group(1)] = variables

    return services


def compose_environment(block_line: str) -> dict[str, str]:
    """`environment:` of the Compose block that starts with this line."""

    lines: list[str] = read("docker-compose.yml").splitlines()
    start: int = lines.index(block_line)
    block_indentation: int = indentation(block_line)
    environment_indentation: int | None = None
    variables: dict[str, str] = {}
    for line in lines[start + 1 :]:
        if line.strip() == "" or line.lstrip().startswith("#"):
            continue

        line_indentation: int = indentation(line)
        if line_indentation <= block_indentation:
            break

        if environment_indentation is None:
            if line.strip() == "environment:":
                environment_indentation = line_indentation
            continue

        if line_indentation <= environment_indentation:
            break

        name, value = line.strip().split(": ", 1)
        variables[name] = value

    return variables


def compose_default(value: str) -> str:
    """The default of `${NAME:-default}`."""

    match = re.fullmatch(r"\$\{[A-Z][A-Z0-9_]*:-(.+)\}", value)
    assert match is not None, value
    return match.group(1)
