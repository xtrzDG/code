from typed_time_provider import Microseconds, WallClock

from app.contracts.registries import RequestRateLimitRegistryContract
from app.contracts.repositories.analytics_repositories import (
    CampaignVisitRepoContract,
)
from app.contracts.use_case_contract import UseCaseContract
from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.dto.analytics.campaign_visits import (
    CampaignVisitCommand,
    CampaignVisitReceipt,
)
from app.schemas.dto.rate_limits import RateLimitCounter
from app.schemas.typings.platform.constrained_integers import RequestsPerWindow
from app.schemas.typings.platform.constrained_strings import RateLimitKey
from app.utilities.channels.widget_rate_limits import (
    describe_client_network,
    refuse_over_limits,
)

KEY_PREFIX: str = "campaign-visit"
# A person opens a link a few times; thirty pages a minute from one network
# is far above that and far below a flood, which the platform cap stops.
VISITS_PER_NETWORK_PER_MINUTE: RequestsPerWindow = RequestsPerWindow(30)
VISITS_PER_PLATFORM_PER_MINUTE: RequestsPerWindow = RequestsPerWindow(600)
REFUSAL: str = "Too many visits reported; the rest are dropped for a minute."


class RecordCampaignVisitUseCase(
    UseCaseContract[CampaignVisitCommand, CampaignVisitReceipt]
):
    """
    Keep one visit of a public page by a campaign link (the cabinet's
    proxy reports it; no cookie, never the address): at most 30 a minute
    per client network and 600 a minute for the whole site (shared by every
    API instance), else RateLimitedError (429). Kept 90 days
    (`PurgeCampaignVisitsUseCase`).
    """

    def __init__(
        self,
        campaign_visit_repo: CampaignVisitRepoContract,
        rate_limit_registry: RequestRateLimitRegistryContract,
        wall_clock: WallClock[Microseconds],
    ) -> None:
        self._campaign_visit_repo: CampaignVisitRepoContract = campaign_visit_repo
        self._rate_limit_registry: RequestRateLimitRegistryContract = (
            rate_limit_registry
        )
        self._wall_clock: WallClock[Microseconds] = wall_clock

    def run(self, input_data: CampaignVisitCommand) -> CampaignVisitReceipt:
        now: Microseconds = self._wall_clock.now_unix()
        counters: list[RateLimitCounter] = [
            RateLimitCounter(
                key=RateLimitKey(f"{KEY_PREFIX}:platform"),
                limit=VISITS_PER_PLATFORM_PER_MINUTE,
            )
        ]
        if input_data.client_ip_address is not None:
            network: str = describe_client_network(input_data.client_ip_address)
            counters.append(
                RateLimitCounter(
                    key=RateLimitKey(f"{KEY_PREFIX}:address:{network}"),
                    limit=VISITS_PER_NETWORK_PER_MINUTE,
                )
            )
        refuse_over_limits(self._rate_limit_registry, counters, REFUSAL, now)

        visit = input_data.visit
        document = CampaignVisitDocument(
            path=visit.path,
            referral_code=visit.referral_code,
            utm_source=visit.utm_source,
            utm_medium=visit.utm_medium,
            utm_campaign=visit.utm_campaign,
            utm_term=visit.utm_term,
            utm_content=visit.utm_content,
            referrer_host=visit.referrer_host,
            country_code=visit.country_code,
            user_agent=visit.user_agent,
            created_at=now,
            updated_at=now,
        )
        self._campaign_visit_repo.add(document)
        return CampaignVisitReceipt(id=document.id)
