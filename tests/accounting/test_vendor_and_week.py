from datetime import date, timedelta
from unittest.mock import Mock

from typed_time_provider import Microseconds

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
    ExpenseCategory,
)
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_documents import AccountingDocument, AccountingFields
from app.schemas.dto.jobs import JobTick
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.schemas.typings.platform.constrained_strings import JobName
from app.use_cases.accounting.document_reminders import DocumentReminders
from app.use_cases.accounting.maintain_accounting_documents_use_case import (
    MaintainAccountingDocumentsUseCase,
)
from app.use_cases.accounting.policy import started
from app.use_cases.accounting.vendor_context import duplicate_or_memory
from app.utilities.accounting.normalization import vendor_key
from tests.accounting.fixtures import enable_documents
from tests.e2e.harness import start_workshop
from tests.e2e.journeys import sign_in_and_create_restaurant


def test_vendor_memory_confirmation_threshold_tolerance_and_tenant_isolation() -> None:
    w = start_workshop()
    with w.client:
        _, _, business = sign_in_and_create_restaurant(w)
        tenant, other = BusinessId(business), BusinessId()
        root = w.container.use_cases.accounting_root()
        repo = root.access.repo

        def source(
            business_id: BusinessId, *, days: int, total: int, confirmed: bool = False
        ) -> AccountingDocument:
            fields = AccountingFields.model_validate(
                {
                    "document_date": date(2026, 3, 2) + timedelta(days=days),
                    "amount_minor": total,
                    "currency": "EUR",
                    "vendor": "Example Co",
                    "category": ExpenseCategory.SERVICES,
                    "tax_id": "DE123456789",
                }
            )
            return AccountingDocument(
                business_id=business_id,
                kind=AccountingKind.RECEIPT,
                media_type=AccountingMediaType.PDF,
                fields=fields,
                vendor_key=vendor_key(fields.vendor),
                state=DocumentReviewState.REVIEWED,
                owner_confirmed=confirmed,
            )

        with w.container.utilities.storage_scope().platform_wide():
            new = source(tenant, days=0, total=4000)
            foreign = source(other, days=0, total=4000, confirmed=True)
            repo.save(foreign)
            assert duplicate_or_memory(repo, new, new.fields, strict=False) == (
                None,
                None,
            )
            old = source(tenant, days=1, total=4001, confirmed=True)
            repo.save(old)
            duplicate, memory = duplicate_or_memory(repo, new, new.fields, strict=False)
            assert duplicate and duplicate.id == old.id and memory is None
            distant = source(tenant, days=3, total=4000)
            assert duplicate_or_memory(repo, distant, distant.fields, strict=True) == (
                None,
                None,
            )
            repo.save(source(tenant, days=5, total=8000, confirmed=False))
            repo.save(source(tenant, days=9, total=5000, confirmed=True))
            assert duplicate_or_memory(repo, distant, distant.fields, strict=True) == (
                None,
                None,
            )
            _, regular = duplicate_or_memory(
                repo, distant, distant.fields, strict=False
            )
            assert (
                regular
                and regular.category is ExpenseCategory.SERVICES
                and regular.tax_id == "DE123456789"
                and regular.amount_minor is None
            )
            repo.save(source(tenant, days=10, total=5700, confirmed=True))
            assert (
                duplicate_or_memory(repo, distant, distant.fields, strict=True)[1]
                == regular
            )
            # Amount tolerance does not cross currency or the one-minor-unit boundary.
            for update in ({"amount_minor": 4003}, {"currency": "USD"}):
                result, _ = duplicate_or_memory(
                    repo, new, new.fields.model_copy(update=update), strict=False
                )
                assert result is None


def test_weekly_digest_retries_without_leaking_source_data_or_repeating_delivery() -> (
    None
):
    w = start_workshop()
    with w.client:
        _, _, business = sign_in_and_create_restaurant(w)
        tenant = BusinessId(business)
        enable_documents(w.container, tenant)
        root = w.container.use_cases.accounting_root()
        repo = root.access.repo
        push, email = Mock(), Mock()
        push.alert.return_value = 0
        email.email_owners.side_effect = [0, 1]
        reminders = DocumentReminders(
            push, email, w.container.utilities.localized_text_resolver()
        )
        runner = MaintainAccountingDocumentsUseCase(
            root.access, w.container.repositories.business_repo(), reminders
        )
        with w.container.utilities.storage_scope().platform_wide():
            now = w.clock.wall_clock.now_unix()
            started(root.access, tenant)
            for state in (
                DocumentReviewState.AUTO_ACCEPTED,
                DocumentReviewState.NEEDS_ONE_ANSWER,
                DocumentReviewState.UNREADABLE,
                DocumentReviewState.EXTRACTION_UNAVAILABLE,
            ):
                repo.save(
                    AccountingDocument(
                        business_id=tenant,
                        kind=AccountingKind.RECEIPT,
                        media_type=AccountingMediaType.PNG,
                        state=state,
                        readings=[Reading(fields=AccountingFields()) for _ in range(2)]
                        if state is DocumentReviewState.UNREADABLE
                        else [],
                        created_at=now,
                        updated_at=now,
                        fields=AccountingFields.model_validate(
                            {"vendor": "Private vendor", "amount_minor": 314159}
                        ),
                    )
                )
            tick = JobTick(
                job_name=JobName("maintain_accounting_documents"),
                scheduled_at=Microseconds(now),
            )
            assert runner.run(tick).processed_count == 0 and not push.alert.called
            w.clock.advance(7 * 86400)
            assert runner.run(tick).processed_count == 0
            assert runner.run(tick).processed_count == 1
            assert (
                runner.run(tick).processed_count == 0
                and email.email_owners.call_count == 2
            )
            assert (
                push.alert.call_args_list[0].args[1].subject
                == push.alert.call_args_list[1].args[1].subject
            )
            texts = push.alert.call_args.args[2]
            for locale in ("en", "ru", "es", "fr", "it"):
                detail = str(texts.brief(LanguageTag(locale)).detail)
                assert "3" in detail and detail.count("1") == 4
                assert "Private" not in detail and "314159" not in detail
            enable_documents(w.container, tenant, enabled=False)
            w.clock.advance(7 * 86400)
            assert (
                runner.run(tick).processed_count == 0
                and email.email_owners.call_count == 2
            )


def test_late_digest_covers_first_upload_and_next_boundary_exactly_once() -> None:
    w = start_workshop()
    with w.client:
        _, _, business = sign_in_and_create_restaurant(w)
        tenant = BusinessId(business)
        enable_documents(w.container, tenant)
        access = w.container.use_cases.accounting_root().access
        reminders = Mock(spec=DocumentReminders)
        reminders.weekly.return_value = True
        runner = MaintainAccountingDocumentsUseCase(
            access, w.container.repositories.business_repo(), reminders
        )

        def file_accepted(at: Microseconds) -> None:
            access.repo.save(
                AccountingDocument(
                    business_id=tenant,
                    kind=AccountingKind.RECEIPT,
                    media_type=AccountingMediaType.PNG,
                    state=DocumentReviewState.AUTO_ACCEPTED,
                    created_at=at,
                    updated_at=at,
                )
            )

        with w.container.utilities.storage_scope().platform_wide():
            start = started(access, tenant).started_at
            # The first upload takes its timestamp just before it creates settings.
            file_accepted(Microseconds(int(start) - 1))
            tick = JobTick(
                job_name=JobName("maintain_accounting_documents"), scheduled_at=start
            )
            w.clock.advance(7 * 86400)
            for _ in range(2):
                file_accepted(w.clock.wall_clock.now_unix())
            w.clock.advance(3600)
            assert runner.run(tick).processed_count == 1
            first = reminders.weekly.call_args.args[1]
            assert first.processed == first.verified == 1
            assert runner.run(tick).processed_count == 0
            w.clock.advance(7 * 86400)
            assert runner.run(tick).processed_count == 1
            second = reminders.weekly.call_args.args[1]
            assert second.processed == second.verified == 2
            w.clock.advance(7 * 86400)
            assert runner.run(tick).processed_count == 0
            assert reminders.weekly.call_count == 2
