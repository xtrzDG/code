"""ElevenLabs' refusals keep the reason it gives, its validation errors too."""

import httpx
import pytest

from app.clients.elevenlabs.elevenlabs_errors import raise_for_error
from app.schemas.exceptions.application_errors import ProviderRejectedMessageError


def test_a_validation_refusal_names_the_field_and_the_reason() -> None:
    response = httpx.Response(
        400,
        json={
            "detail": [
                {
                    "loc": ["body", "conversation_config", "tts", "model_id"],
                    "msg": "English Agents must use turbo or flash v2.",
                }
            ]
        },
    )

    with pytest.raises(
        ProviderRejectedMessageError,
        match=r"conversation_config\.tts\.model_id: English Agents must use",
    ):
        raise_for_error(response, "/v1/convai/agents/create")


def test_a_refusal_with_a_message_keeps_it() -> None:
    response = httpx.Response(400, json={"detail": {"message": "Bad voice."}})

    with pytest.raises(ProviderRejectedMessageError, match="Bad voice"):
        raise_for_error(response, "/v1/convai/agents/create")
