"""The orphan releaser requires an unambiguous match in the account's owned numbers."""

import pytest

from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.telephony.strings import ProviderPhoneNumberId
from tests.channels.recording_transport import RecordingTransport
from tests.contracts.contract_files import load_json_fixture
from tests.contracts.twilio.test_twilio_phone_numbers import (
    ACCOUNT,
    BUY_PATH,
    PURCHASE,
    RELEASE_PATH,
    client,
)


def test_lookup_checks_the_exact_number_and_friendly_name_in_this_account() -> None:
    transport = RecordingTransport()
    row = load_json_fixture("twilio", "incoming_phone_number_created.json")
    transport.respond(
        "GET", BUY_PATH, {"incoming_phone_numbers": [row], "next_page_uri": None}
    )
    assert client(transport).find_purchase(PURCHASE) == ProviderPhoneNumberId(
        row["sid"]
    )
    [request] = transport.requests
    assert (
        request.url.path == f"/2010-04-01/Accounts/{ACCOUNT}/IncomingPhoneNumbers.json"
    )
    assert dict(request.url.params) == {
        "PhoneNumber": str(PURCHASE.phone_number),
        "FriendlyName": str(PURCHASE.label),
    }


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("phone_number", "+15125550187"),
        ("friendly_name", "Unrelated line"),
        ("sid", "invalid"),
        ("account_sid", "AC" + "f" * 32),
    ],
)
def test_same_account_inventory_requires_a_match_on_all_identity_fields(
    field: str, value: str
) -> None:
    transport = RecordingTransport()
    row = load_json_fixture("twilio", "incoming_phone_number_created.json")
    row[field] = value
    transport.respond(
        "GET", BUY_PATH, {"incoming_phone_numbers": [row], "next_page_uri": None}
    )
    assert client(transport).find_purchase(PURCHASE) is None


def test_partial_and_ambiguous_inventory_never_prove_a_purchase() -> None:
    row = load_json_fixture("twilio", "incoming_phone_number_created.json")
    pages: tuple[dict[str, object], ...] = (
        {"incoming_phone_numbers": []},
        {"incoming_phone_numbers": [row, row]},
        {"incoming_phone_numbers": [row], "next_page_uri": "/page2"},
    )
    for body in pages:
        transport = RecordingTransport()
        transport.respond("GET", BUY_PATH, body)
        assert client(transport).find_purchase(PURCHASE) is None


def test_refused_inventory_keeps_its_error() -> None:
    transport = RecordingTransport()
    transport.respond("GET", BUY_PATH, {}, status_code=503)
    with pytest.raises(ExternalServiceError):
        client(transport).find_purchase(PURCHASE)


@pytest.mark.parametrize("status", [202, 302, 404])
def test_unconfirmed_delete_does_not_acknowledge_a_return(status: int) -> None:
    transport = RecordingTransport()
    transport.respond("DELETE", RELEASE_PATH, {}, status_code=status)
    with pytest.raises(ExternalServiceError):
        client(transport).release_number(ProviderPhoneNumberId("PN" + "0" * 30 + "42"))
