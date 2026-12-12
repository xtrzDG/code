from collections.abc import Iterator
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pytest

from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DocumentReviewState,
)
from app.schemas.constants.users import BusinessMemberRole
from app.schemas.domain.accounting_documents import AccountingDocument, AccountingFields
from app.schemas.dto.jobs import JobTick
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.platform.constrained_strings import JobName
from app.use_cases.accounting.document_reminders import DocumentReminders
from app.use_cases.accounting.maintain_accounting_documents_use_case import (
    MaintainAccountingDocumentsUseCase,
)
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import photo
from tests.e2e.harness import Workshop, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant


@pytest.fixture
def world(tmp_path: Path) -> Iterator[tuple[Workshop, BusinessId]]:
    w = start_workshop({**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)})
    with w.client:
        _, _, business = sign_in_and_create_restaurant(w)
        yield w, BusinessId(business)


def test_only_reviewed_dates_remind_owners_and_repeat_safely(
    world: tuple[Workshop, BusinessId],
) -> None:
    w, tenant = world
    container = w.container
    root = container.use_cases.accounting_root()
    enable_documents(container, tenant)
    alerts, email = Mock(), Mock()
    alerts.alert.return_value = 0
    email.email_owners.return_value = 1
    reminders = DocumentReminders(
        alerts, email, container.utilities.localized_text_resolver()
    )
    runner = MaintainAccountingDocumentsUseCase(
        root.access, container.repositories.business_repo(), reminders
    )
    with container.utilities.storage_scope().platform_wide():
        business = container.repositories.business_repo().get(tenant)
        assert business
        now = w.clock.wall_clock.now_unix()
        tick = JobTick(
            job_name=JobName("maintain_accounting_documents"), scheduled_at=now
        )
        dates = AccountingFields(
            due_date=date(2026, 10, 8), expiry_date=date(2026, 10, 12)
        )
        row = AccountingDocument(
            business_id=tenant,
            kind=AccountingKind.PERMIT,
            media_type=AccountingMediaType.PNG,
            state=DocumentReviewState.NEEDS_ONE_ANSWER,
            fields=dates,
            created_at=now,
            updated_at=now,
        )
        root.access.repo.save(row)
        assert runner.run(tick).processed_count == 0
        root.access.repo.save(
            row.model_copy(update={"state": DocumentReviewState.REVIEWED})
        )
        assert runner.run(tick).processed_count == 1
        assert runner.run(tick).processed_count == 0
        assert email.email_owners.call_count == 2
        for call in alerts.alert.call_args_list:
            alert = call.args[1]
            assert alert.recipient_user_ids == [
                member.user_id
                for member in business.members
                if member.role is BusinessMemberRole.OWNER
            ]
            assert alert.contact_channels == [] and alert.target.value == "documents"
        updated = root.access.repo.get(tenant, row.id)
        assert (
            updated
            and updated.reminded_due == dates.due_date
            and updated.reminded_expiry == dates.expiry_date
        )
        # A newly corrected date can notify once more; disabling suppresses it.
        root.access.repo.save(
            updated.model_copy(
                update={"fields": AccountingFields(due_date=date(2026, 10, 9))}
            )
        )
        enable_documents(container, tenant, enabled=False)
        assert runner.run(tick).processed_count == 0
        enable_documents(container, tenant)
        assert runner.run(tick).processed_count == 1
        assert email.email_owners.call_count == 3


def test_crash_after_writing_original_recovers_manual_review(
    world: tuple[Workshop, BusinessId],
) -> None:
    w, tenant = world
    root = w.container.use_cases.accounting_root()
    now = w.clock.wall_clock.now_unix()
    with w.container.utilities.storage_scope().platform_wide():
        rows = [
            AccountingDocument(
                business_id=tenant,
                kind=AccountingKind.INVOICE,
                media_type=AccountingMediaType.PNG,
                state=DocumentReviewState.UPLOADING,
                created_at=now,
                updated_at=now,
            )
            for _ in range(2)
        ]
        for row in rows:
            root.access.repo.save(row)
        root.access.vault.put(tenant, rows[0].id, photo())
        w.clock.advance(3601)
        root.maintenance.operate(
            JobTick(job_name=JobName("maintain_accounting_documents"), scheduled_at=now)
        )
        saved = root.access.repo.get(tenant, rows[0].id)
        assert saved and saved.state is DocumentReviewState.EXTRACTION_UNAVAILABLE
        assert root.access.repo.get(tenant, rows[1].id) is None
