"""Resolve only the verified sender, inside the destination business scope."""

from app.containers.role_chain_factories import business_scoped_operator
from app.contracts.operator_contract import OperatorContract
from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.storage import StorageScopeContract
from app.schemas.dto.accounting_mail import MailRoute
from app.schemas.typings.users.prefixed_id import UserId
from app.use_cases.accounting.resolve_mail_sender_use_case import (
    ResolveMailSenderUseCase,
)


def mail_sender_operator(
    businesses: BusinessRepoContract,
    users: UserRepoContract,
    scope: StorageScopeContract,
) -> OperatorContract[MailRoute, UserId]:
    return business_scoped_operator(ResolveMailSenderUseCase(businesses, users), scope)
