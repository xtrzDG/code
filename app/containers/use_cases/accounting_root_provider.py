from dependency_injector.providers import Factory, Singleton

from app.adapters.llm.accounting_extraction_adapter import AccountingExtractionAdapter
from app.containers.accounting.accounting_root import AccountingRoot
from app.containers.adapters.adapters_container import AdaptersContainer
from app.containers.config import ConfigContainer
from app.containers.facilitators import FacilitatorsContainer
from app.containers.factories import select_menu_extraction_model_id
from app.containers.owner_notice_factories import owner_account_email_facilitator
from app.containers.registries import RegistriesContainer
from app.containers.repositories import RepositoriesContainer
from app.containers.time_provider import TimeProviderContainer
from app.containers.use_cases.account_use_cases import AccountUseCasesContainer
from app.containers.use_cases.spend_guard_use_cases import admit_owner_action_factory
from app.containers.utilities import UtilitiesContainer
from app.contracts.accounting import AccountingExtractionContract
from app.contracts.llm_clients import OpenAiResponsesClientContract
from app.contracts.monitoring import SignalCounterAdapterContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.constants.assistants import LlmProvider
from app.use_cases.accounting.document_access import DocumentAccess
from app.use_cases.accounting.document_reminders import DocumentReminders


def build_accounting_extractor(
    settings: AppSettings,
    client: OpenAiResponsesClientContract,
    signals: SignalCounterAdapterContract,
) -> AccountingExtractionAdapter:
    configured = client if LlmProvider.OPENAI in settings.keyed_llm_providers else None
    return AccountingExtractionAdapter(
        configured,
        select_menu_extraction_model_id(settings),
        settings.accounting_verification_model,
        signals,
    )


def accounting_root_provider(
    accounts: AccountUseCasesContainer,
    registries: RegistriesContainer,
    repositories: RepositoriesContainer,
    extractor: Factory[AccountingExtractionContract],
    adapters: AdaptersContainer,
    config: ConfigContainer,
    facilitators: FacilitatorsContainer,
    utilities: UtilitiesContainer,
    time_provider: TimeProviderContainer,
) -> Singleton[AccountingRoot]:
    settings = config.app_settings
    clock = time_provider.microsecond_wall_clock
    return Singleton(
        AccountingRoot,
        access=Factory(
            DocumentAccess,
            authorize=accounts.authorize_business_access_use_case,
            flags=repositories.feature_flag_gate,
            repo=repositories.accounting_document_repo,
            books=repositories.accounting_book_repo,
            vault=adapters.accounting_vault,
            admit=admit_owner_action_factory(registries, facilitators, time_provider),
            extractor=extractor,
            signals=adapters.signal_counter,
            deletions=repositories.business_deletion_repo,
            unit=adapters.storage_unit_of_work,
            audit=repositories.audit_log_repo,
            locks=adapters.advisory_locks,
            clock=clock,
        ),
        storage_scope=utilities.storage_scope,
        businesses=repositories.business_repo,
        reminders=Factory(
            DocumentReminders,
            alerts=facilitators.staff_alert_facilitator,
            email=owner_account_email_facilitator(
                repositories,
                facilitators,
                utilities,
                settings.provided.cabinet_base_url,
                clock,
            ),
            resolver=utilities.localized_text_resolver,
        ),
    )
