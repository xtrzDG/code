from typing import Protocol

from app.contracts.adapter_contract import AdapterContract
from app.schemas.dto.setup.first_answer_call import OwnerVoicePreview
from app.schemas.typings.voice.booleans import IsPreviewCallAvailable


class FirstAnswerCallerContract(AdapterContract, Protocol):
    def is_available(self) -> IsPreviewCallAvailable:
        raise NotImplementedError

    def request_call(self, preview: OwnerVoicePreview) -> None:
        raise NotImplementedError
