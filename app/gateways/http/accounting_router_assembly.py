from functools import partial

from fastapi import APIRouter

from app.containers.accounting.autopilot_operators import AutopilotOperators
from app.containers.app import AppContainer
from app.gateways.http.accounting_autopilot_routes import autopilot_router
from app.gateways.http.accounting_book_routes import accounting_book_router
from app.gateways.http.accounting_routes import build_accounting_router
from app.gateways.http.user_authentication import CurrentUserDependency
from app.utilities.accounting_mail import get_business_forwarding_address


def accounting_router(
    container: AppContainer,
    current_user: CurrentUserDependency,
) -> APIRouter:
    root = container.use_cases.accounting_root()
    ops = AutopilotOperators(
        root.access,
        container.utilities.storage_scope(),
        container.use_cases.platform.authorize_platform_admin_use_case(),
        container.repositories.user_repo(),
        partial(
            get_business_forwarding_address,
            app_settings=container.config.app_settings(),
        ),
    )
    combined = APIRouter()
    combined.include_router(
        accounting_book_router(
            root.read_book, root.change_book, root.export_book, current_user
        )
    )
    combined.include_router(
        autopilot_router(
            ops.settings,
            ops.update,
            ops.weekly,
            ops.answer,
            ops.undo,
            ops.retry,
            ops.history,
            ops.crop,
            ops.precision,
            current_user,
        )
    )
    combined.include_router(
        build_accounting_router(
            root.availability,
            root.documents,
            root.upload,
            root.review,
            root.delete,
            root.month,
            root.original,
            root.csv,
            root.zip,
            current_user,
        )
    )
    return combined
