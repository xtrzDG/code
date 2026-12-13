from datetime import date
from pathlib import Path

import pytest

from app.containers.app import AppContainer
from app.schemas.constants.accounting import (
    AccountingKind,
    AccountingMediaType,
    DisputedField,
)
from app.schemas.domain.accounting_decisions import Reading
from app.schemas.domain.accounting_fields import AccountingFields
from app.schemas.typings.accounting.prefixed_id import AccountingDocumentId
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.utilities.accounting.decision import choice
from scripts.visual_api import replace_provider
from tests.accounting.fixtures import enable_documents
from tests.accounting.originals import encoded, photo
from tests.e2e.harness import bearer, start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT
from tests.e2e.journeys import sign_in_and_create_restaurant


class CurrencyReader:
    def extract(
        self, media_type: AccountingMediaType, content: bytes, *, verifying: bool
    ) -> Reading:
        # Equal tax integers mean different amounts (USD 0.04 vs JPY 4).
        total, subtotal = (1200, 1196) if verifying else (1234, 1230)
        return Reading(
            kind=AccountingKind.INVOICE,
            fields=AccountingFields(
                currency=CurrencyCode("JPY" if verifying else "USD"),
                document_date=date(2026, 1, 5),
                amount_minor=MoneyAmountMinor(total),
                subtotal_minor=MoneyAmountMinor(subtotal),
                tax_minor=MoneyAmountMinor(4),
            ),
        )


def install_currency_reader(container: AppContainer) -> None:
    replace_provider(container.use_cases.accounting_extractor, CurrencyReader())


@pytest.mark.parametrize(
    ("side", "currency", "amounts", "total_minor"),
    [
        ("first", "USD", ("12.34", "12.30", "0.04"), 1234),
        ("second", "JPY", ("1200", "1196", "4"), 1200),
    ],
)
def test_accounted_money_matches_the_currency_and_every_displayed_choice(
    tmp_path: Path,
    side: str,
    currency: str,
    amounts: tuple[str, str, str],
    total_minor: int,
) -> None:
    workshop = start_workshop(
        {**E2E_ENVIRONMENT, "RECORDINGS_DIRECTORY": str(tmp_path)},
        prepare=install_currency_reader,
    )
    with workshop.client as client:
        token, _, business = sign_in_and_create_restaurant(workshop)
        enable_documents(workshop.container, BusinessId(business))
        owner = bearer(token)
        url = f"/v1/businesses/{business}/documents"
        upload = client.post(
            url,
            headers=owner,
            json={"media_type": "image/png", "data_base64": encoded(photo())},
        )
        assert upload.status_code == 201, upload.text
        data = upload.json()
        answer = f"{url}/{data['id']}/answer"
        assert data["question"]["field"] == "currency"
        assert not data["include_in_spend"]
        assert all(
            data["fields"][name] is None
            for name in ("amount_minor", "subtotal_minor", "tax_minor")
        )
        other = "second" if side == "first" else "first"
        for field, amount in zip(("total", "subtotal", "tax"), amounts, strict=True):
            response = client.post(
                answer,
                headers=owner,
                json={"expected_updated_at": data["updated_at"], "choice": side},
            )
            assert response.status_code == 200, response.text
            data = response.json()
            assert (
                data["fields"]["currency"] == currency and not data["include_in_spend"]
            )
            assert data["question"]["field"] == field
            assert data["question"]["options"] == [{"key": side, "value": amount}]
            if field == "total":
                # A previously stored question could advertise both currencies.
                repo = workshop.container.use_cases.accounting_root().access.repo
                with workshop.container.utilities.storage_scope().platform_wide():
                    row = repo.get(
                        BusinessId(business), AccountingDocumentId(data["id"])
                    )
                    assert row is not None
                    stale = choice(DisputedField.TOTAL, *row.readings)
                    assert stale is not None and len(stale.options) == 2
                    repo.save(row.model_copy(update={"question": stale}))
                refreshed = client.get(url, headers=owner).json()["items"][0]
                assert refreshed["question"]["options"] == data["question"]["options"]
            wrong = client.post(
                answer,
                headers=owner,
                json={"expected_updated_at": data["updated_at"], "choice": other},
            )
            assert wrong.status_code == 422
        confirmed = client.post(
            answer,
            headers=owner,
            json={"expected_updated_at": data["updated_at"], "choice": side},
        ).json()
        assert confirmed["state"] == "reviewed" and confirmed["include_in_spend"]
        assert confirmed["fields"]["amount_minor"] == total_minor
        monthly = client.get(f"{url}/months/2026-01", headers=owner)
        assert monthly.status_code == 200, monthly.text
        assert monthly.json()["spend"] == [
            {"currency": currency, "category": None, "amount_minor": total_minor}
        ]
