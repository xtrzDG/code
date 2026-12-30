"""A signed customer message reaches the model, books once and is sent back by Meta."""

import json
import re

import httpx
import pytest

from app.clients.meta.meta_graph_client import MetaGraphClient
from app.schemas.constants.channels import ChannelKind
from app.utilities.channels.channel_endpoints import META_SIGNATURE_HEADER
from tests.channels.channels_payloads import sign_meta
from tests.channels.channels_settings import (
    META_APP_SECRET,
    PAGE_ACCESS_TOKEN,
    WHATSAPP_SYSTEM_TOKEN,
)
from tests.channels.meta_payloads import (
    INSTAGRAM_ID,
    PAGE_ID,
    PHONE_NUMBER_ID,
    page_message,
    page_webhook,
    whatsapp_message,
    whatsapp_webhook,
)
from tests.e2e.edge_fakes import RecordedHttp, build_transport
from tests.e2e.harness import start_workshop
from tests.e2e.harness_settings import E2E_ENVIRONMENT, JsonObject
from tests.e2e.journeys import BOOKING_REQUEST_RU, open_restaurant
from tests.e2e.workshop_container import replace_provider

SENDER = "995555000001"


def answer_meta(request: httpx.Request) -> JsonObject:
    path = request.url.path
    if request.method == "GET" and path.endswith(PAGE_ID):
        return {
            "id": PAGE_ID,
            "name": "Test Restaurant",
            "instagram_business_account": {"id": INSTAGRAM_ID},
        }
    if request.method == "GET" and path.endswith(PHONE_NUMBER_ID):
        return {"id": PHONE_NUMBER_ID, "display_phone_number": "+1 202-555-0100"}
    if path.endswith("/subscribed_apps"):
        return {"success": True}
    if path.endswith("/messages"):
        return (
            {"messages": [{"id": "wamid.reply"}]}
            if PHONE_NUMBER_ID in path
            else {"message_id": "mid.reply"}
        )
    raise AssertionError(f"Unexpected Meta request to {path}")


@pytest.mark.parametrize(
    "channel", [ChannelKind.WHATSAPP, ChannelKind.MESSENGER, ChannelKind.INSTAGRAM]
)
def test_connected_meta_channel_delivers_the_assistants_booking_reply(
    channel: ChannelKind,
) -> None:
    http = RecordedHttp()
    graph = MetaGraphClient(transport=build_transport(http, answer_meta))
    running = start_workshop(
        {
            **E2E_ENVIRONMENT,
            "META_APP_SECRET": META_APP_SECRET,
            "WHATSAPP_SYSTEM_USER_TOKEN": WHATSAPP_SYSTEM_TOKEN,
        },
        prepare=lambda container: replace_provider(
            container.clients.meta_graph_client, graph
        ),
    )
    with running.client as client:
        site = open_restaurant(running)
        is_whatsapp = channel is ChannelKind.WHATSAPP
        credentials = (
            {"phone_number_id": PHONE_NUMBER_ID}
            if is_whatsapp
            else {"page_id": PAGE_ID, "page_access_token": PAGE_ACCESS_TOKEN}
        )
        connected = client.put(
            f"{site.base}/channels/{channel.value}",
            json=credentials,
            headers=site.headers,
        )
        assert connected.status_code == 200, connected.text
        seconds = int(running.clock.wall_clock.now_unix()) // 1_000_000
        if is_whatsapp:
            message = whatsapp_message(
                SENDER, BOOKING_REQUEST_RU, extra={"timestamp": str(seconds)}
            )
            envelope = whatsapp_webhook([message])
        else:
            page_id = INSTAGRAM_ID if channel is ChannelKind.INSTAGRAM else PAGE_ID
            message = page_message(SENDER, BOOKING_REQUEST_RU, page_id)
            message["timestamp"] = seconds * 1000
            envelope = page_webhook(
                "instagram" if channel is ChannelKind.INSTAGRAM else "page",
                page_id,
                [message],
            )
        body = json.dumps(envelope).encode()
        headers = {
            "Content-Type": "application/json",
            META_SIGNATURE_HEADER: sign_meta(body),
        }
        received = client.post(
            "/v1/channels/meta/webhook", content=body, headers=headers
        )
        assert received.status_code == 200, received.text
        assert received.json()["queued"] == 1
        assert running.run_queued_jobs().failures == 0
        repeated = client.post(
            "/v1/channels/meta/webhook", content=body, headers=headers
        )
        assert repeated.status_code == 200, repeated.text
        assert repeated.json()["duplicates"] == 1
        assert repeated.json()["queued"] == 0
        assert running.run_queued_jobs().failures == 0
        listed = client.get(f"{site.base}/bookings", headers=site.headers)
        assert listed.status_code == 200, listed.text
        [booking] = listed.json()["items"]
        assert booking["status"] == "confirmed"
        assert booking["date"] == "2026-10-06"
        assert booking["time"] == "19:00"
        assert booking["source_channel"] == channel.value

        transcript = client.get(
            f"{site.base}/conversations/{booking['conversation_id']}/messages",
            headers=site.headers,
        )
        assert transcript.status_code == 200, transcript.text
        messages = transcript.json()["items"]
        assert [
            message["text"] for message in messages if message["author"] == "customer"
        ] == [BOOKING_REQUEST_RU]
        [assistant] = [
            message for message in messages if message["author"] == "assistant"
        ]
        assert assistant["direction"] == "outbound"
        assert assistant["language"] == "ru"
        text = assistant["text"]
        assert text.startswith("Здравствуйте! Я AI-ассистент «Salobie Bia».")
        assert re.search(r"\b(?:Ваш столик забронирован на|Бронь подтверждена)\b", text)
        assert re.findall(r"\b\d{1,2}:\d{2}\b", text) == [booking["time"]]

        [sent] = http.bodies("/messages")
        if is_whatsapp:
            assert sent["to"] == SENDER
            assert sent["text"]["body"] == text
        else:
            assert sent["recipient"]["id"] == SENDER
            assert sent["message"]["text"] == text
