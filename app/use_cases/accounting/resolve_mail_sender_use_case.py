"""A signed relay may name an actual, verified owner only, never a delegate."""

from app.contracts.repositories.business_repositories import BusinessRepoContract
from app.contracts.repositories.user_repositories import UserRepoContract
from app.schemas.constants.users import BusinessMemberRole, LoginMethod
from app.schemas.dto.accounting_mail import MailRoute
from app.schemas.exceptions.application_errors import AccessDeniedError
from app.schemas.typings.users.prefixed_id import UserId


class ResolveMailSenderUseCase:
    def __init__(
        self,
        businesses: BusinessRepoContract,
        users: UserRepoContract,
    ) -> None:
        self._businesses = businesses
        self._users = users

    def run(self, input_data: MailRoute) -> UserId:
        owner = self._users.find_by_email(input_data.sender)
        company = self._businesses.get(input_data.business_id)
        if (
            owner is None
            or not owner.is_verified
            or owner.login_method is not LoginMethod.EMAIL
            or owner.email != input_data.sender
            or company is None
            or not any(
                member.user_id == owner.id and member.role is BusinessMemberRole.OWNER
                for member in company.members
            )
        ):
            raise AccessDeniedError("Document delivery refused.")
        return owner.id
