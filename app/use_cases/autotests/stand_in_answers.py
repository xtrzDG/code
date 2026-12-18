"""
Refusals of the platform's test models. The AI customer and the judge of an
autotest run on LLM_JUDGE_MODEL_ID; when that model declines a request (an
attack in the transcript can draw a refusal), it says nothing of the
assistant under test, so the same request is asked once more as the
deployment's chat model (LLM_MODEL_ID) when that is another model. The
provider adapters convert each other's assistant turns, so a conversation
one model began can go on with the other.
"""

import logging

from app.contracts.llm import LlmAdapterContract
from app.schemas.dto.conversations import LlmRequest, LlmResponse
from app.schemas.exceptions.application_errors import LlmRefusedError
from app.schemas.typings.assistants.constrained_strings import LlmModelId

LOGGER: logging.Logger = logging.getLogger(__name__)


def complete_with_stand_in(
    adapter: LlmAdapterContract,
    request: LlmRequest,
    stand_in_model_id: LlmModelId,
    subject: str,
) -> tuple[LlmResponse, LlmModelId]:
    """
    The answer to `request` and the model that gave it: the model asked (or
    the provider's fallback that answered for it), else `stand_in_model_id`
    asked once more after the model asked declined. `subject` names the
    caller in the warning logged then.

    Raises:
        LlmRefusedError: the model declined and the stand-in is the same
            model, or the stand-in declined too.
        ExternalServiceError: a provider failed.
    """

    try:
        return answered_by(adapter.complete(request), request.model_id)
    except LlmRefusedError:
        if stand_in_model_id == request.model_id:
            raise

    LOGGER.warning(
        "%s: the model %s declined to answer; asking the chat model %s instead.",
        subject,
        request.model_id,
        stand_in_model_id,
    )
    return answered_by(
        adapter.complete(request.model_copy(update={"model_id": stand_in_model_id})),
        stand_in_model_id,
    )


def answered_by(
    response: LlmResponse, asked_model_id: LlmModelId
) -> tuple[LlmResponse, LlmModelId]:
    """A response and the model that wrote it (a fallback names itself)."""

    return response, response.fallback_model_id or asked_model_id
