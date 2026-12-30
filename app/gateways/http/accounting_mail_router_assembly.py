"""One relay, sharing exactly the cabinet upload pipeline and owner checks."""

from fastapi import APIRouter

from app.containers.accounting.mail_operators import mail_sender_operator
from app.containers.app import AppContainer
from app.gateways.http.accounting_mail_routes import build_mail_router


def accounting_mail_router(container: AppContainer) -> APIRouter:
    idempotency = container.operators.idempotency
    return build_mail_router(
        container.config.app_settings(),
        container.time_provider.microsecond_wall_clock(),
        mail_sender_operator(
            container.repositories.business_repo(),
            container.repositories.user_repo(),
            container.utilities.storage_scope(),
        ),
        container.use_cases.accounting_root().upload,
        idempotency.claim_idempotency_key_operator(),
        idempotency.finish_idempotent_request_operator(),
    )
