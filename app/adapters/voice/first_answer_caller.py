"""Private onboarding previews through the isolated agent and dedicated line."""

from app.contracts.first_answer_call import FirstAnswerCallerContract
from app.contracts.voice_check_clients import ElevenLabsPlatformClientContract
from app.schemas.configurations.app_settings import AppSettings
from app.schemas.dto.setup.first_answer_call import OwnerVoicePreview
from app.schemas.exceptions.application_errors import ExternalServiceError
from app.schemas.typings.voice.booleans import IsPreviewCallAvailable


class ElevenLabsFirstAnswerCaller(FirstAnswerCallerContract):
    def __init__(
        self, settings: AppSettings, client: ElevenLabsPlatformClientContract
    ) -> None:
        self._agent = settings.voice_agents.preview_agent_id
        self._line = settings.voice_agents.preview_phone_number_id
        self._has_key = bool(settings.elevenlabs_api_key)
        self._client = client

    def is_available(self) -> IsPreviewCallAvailable:
        return bool(self._agent and self._line and self._has_key)

    def request_call(self, preview: OwnerVoicePreview) -> None:
        if not self.is_available():
            raise ExternalServiceError("The voice preview is unavailable.")
        self._client.request_outbound_call(
            {
                "agent_id": self._agent,
                "agent_phone_number_id": self._line,
                "to_number": preview.destination,
                "call_recording_enabled": False,
                "conversation_initiation_client_data": {
                    "dynamic_variables": {
                        "service": preview.service,
                        "price": preview.price,
                        "language": preview.language,
                    },
                },
            }
        )
