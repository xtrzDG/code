"""An explicit test of the entered service on the owner's own verified phone."""

from typed_time_provider import Microseconds, WallClock

from app.contracts.first_answer_call import FirstAnswerCallerContract
from app.contracts.registries import RequestRateLimitRegistryContract
from app.contracts.repositories.knowledge_repositories import KnowledgeItemRepoContract
from app.contracts.repositories.user_repositories import UserRepoContract
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.constants.businesses import BusinessStatus
from app.schemas.constants.knowledge import KnowledgeItemKind
from app.schemas.constants.spend import SpendLevel
from app.schemas.constants.users import BusinessMemberRole, LoginMethod
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.access import BusinessAccessRequest
from app.schemas.dto.billing import Money
from app.schemas.dto.rate_limits import RateLimitCounter
from app.schemas.dto.setup.first_answer_call import (
    FirstAnswerCallCommand,
    FirstAnswerCallView,
    OwnerVoicePreview,
)
from app.schemas.dto.spend_guard import SpendCheckRequest, SpendVerdict
from app.schemas.exceptions.application_errors import (
    ConflictError,
    NotFoundError,
    RateLimitedError,
)
from app.schemas.typings.platform.constrained_integers import (
    RateWindowSeconds,
    RequestsPerWindow,
)
from app.schemas.typings.platform.constrained_strings import RateLimitKey
from app.utilities.channels.transfer_destinations import is_transfer_destination_allowed
from app.utilities.limits.owner_action_limits import DAY_SECONDS
from app.utilities.money.money_formatting import format_money


class FirstAnswerCallUseCase(
    UseCaseContract[FirstAnswerCallCommand, FirstAnswerCallView]
):
    def __init__(
        self,
        authorize_business_access: UseCaseContract[
            BusinessAccessRequest, BusinessDocument
        ],
        user_repo: UserRepoContract,
        knowledge_item_repo: KnowledgeItemRepoContract,
        caller: FirstAnswerCallerContract,
        check_business_spend: UseCaseContract[SpendCheckRequest, SpendVerdict],
        rate_limits: RequestRateLimitRegistryContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._authorize = authorize_business_access
        self._users = user_repo
        self._items = knowledge_item_repo
        self._caller = caller
        self._check_spend = check_business_spend
        self._rate_limits = rate_limits
        self._clock = wall_clock

    def run(self, input_data: FirstAnswerCallCommand) -> FirstAnswerCallView:
        business = self._authorize.run(
            BusinessAccessRequest(
                user_id=input_data.user_id,
                business_id=input_data.business_id,
                required_role=BusinessMemberRole.OWNER,
            )
        )
        user = self._users.get(input_data.user_id)
        if (
            user is None
            or not user.is_verified
            or user.login_method is not LoginMethod.PHONE
            or not user.phone_number
            or business.status
            not in (BusinessStatus.ONBOARDING, BusinessStatus.TESTING)
            or not is_transfer_destination_allowed(
                user.phone_number, business.country_code
            )
            or not self._caller.is_available()
        ):
            if input_data.is_requested:
                raise ConflictError(
                    "A configured preview line and a verified owner phone are required."
                )
            return FirstAnswerCallView(is_available=False)
        item = self._items.get(business.id, input_data.item_id)
        if (
            item is None
            or not item.is_active
            or item.kind in (KnowledgeItemKind.FAQ, KnowledgeItemKind.POLICY)
            or item.price_minor is None
        ):
            raise NotFoundError("The service to preview is unavailable.")
        if not input_data.is_requested:
            return FirstAnswerCallView(is_available=True)
        # Check/consume before dispatch. A timeout may mean the call was placed.
        # A second tab, a different key or another tenant must not double-dial.
        now = self._clock.now_unix()
        if (
            self._check_spend.run(SpendCheckRequest(business=business, now=now)).level
            is SpendLevel.HARD_LIMIT
        ):
            raise ConflictError("Voice previews are paused.")
        counters = [
            RateLimitCounter(
                key=RateLimitKey(f"first-call:owner:{user.id}"),
                limit=RequestsPerWindow(1),
            ),
            RateLimitCounter(
                key=RateLimitKey("first-call:platform"), limit=RequestsPerWindow(100)
            ),
        ]
        window = RateWindowSeconds(DAY_SECONDS)
        full = self._rate_limits.try_acquire_all(counters, window, now)
        if full is not None:
            raise RateLimitedError(
                "The voice preview limit has been reached.",
                retry_after_seconds=self._rate_limits.seconds_until_free(
                    next(counter for counter in counters if counter.key == full),
                    window,
                    now,
                ),
            )
        self._caller.request_call(
            OwnerVoicePreview(
                destination=user.phone_number,
                service=item.title,
                language=user.locale,
                price=format_money(
                    Money(
                        amount_minor=item.price_minor,
                        currency_code=item.currency_code or business.currency_code,
                    ),
                    user.locale,
                ),
            )
        )
        return FirstAnswerCallView(is_available=True, is_requested=True)
