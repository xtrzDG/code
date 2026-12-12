from dependency_injector.providers import Factory, Singleton

from app.containers.accounting.accounting_root import AccountingRoot
from app.containers.use_cases.accounting_root_provider import (
    accounting_root_provider,
    build_accounting_extractor,
)
from app.containers.use_cases.core_use_cases_container import CoreUseCasesContainer
from app.containers.use_cases.niche_text_use_cases import NicheTextUseCasesContainer
from app.contracts.accounting import AccountingExtractionContract


class AccountingUseCasesContainer(NicheTextUseCasesContainer):
    """The owner document workspace and its maintenance job."""

    accounting_extractor: Factory[AccountingExtractionContract] = Factory(
        build_accounting_extractor,
        settings=CoreUseCasesContainer.config.app_settings,
        client=CoreUseCasesContainer.clients.openai_responses_client,
        signals=CoreUseCasesContainer.adapters.signal_counter,
    )

    accounting_root: Singleton[AccountingRoot] = accounting_root_provider(
        CoreUseCasesContainer.accounts,
        CoreUseCasesContainer.registries,
        CoreUseCasesContainer.repositories,
        accounting_extractor,
        CoreUseCasesContainer.adapters,
        CoreUseCasesContainer.config,
        CoreUseCasesContainer.facilitators,
        CoreUseCasesContainer.utilities,
        CoreUseCasesContainer.time_provider,
    )
