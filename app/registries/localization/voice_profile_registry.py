"""
The voice of the phone assistant in each language (ElevenLabs voices).

A language the low-latency speech model says well (Italian, English,
Spanish, French, German, Russian, Ukrainian) gets it; Georgian, Hebrew and
every other language get the conversational v3 model, the platform's model with the
widest choice of languages, and a steadier voice: a model that speaks a
language less often drifts less when it speaks evenly. The voices are
premade voices of the ElevenLabs library, which every workspace has.

The delivery is warm and upbeat ("a smile in the voice"): the
low-latency voices speak a little livelier (a lower stability) and a
touch faster than their natural pace; the v3 voices keep the steadier
setting, since a lively v3 voice drifts in the languages it speaks less
often. Stability stays at 0.4 or above (below that a flash voice wobbles)
and the speed at 1.05 at most (phone audio is narrow, and a caller who
asks to slow down only gets shorter sentences, not a slower voice).

Each language also has the short phrases the agent says while its answer
is late ("One sec…"), in that language; a language without its own says a
sound ("Mmm…") that fits every language and promises no time. The
French, Georgian, Hebrew, Ukrainian, Italian, Spanish and German phrases are a
draft until a native speaker checks them with the pilot calls
(docs/LAUNCH.md, 4.6).

The choice is a starting point: the pilot calls in Italy measure how
callers understand each voice and how often a booking comes out right,
and this table changes with what they show (docs/LAUNCH.md, 4.6).
"""

from collections.abc import Mapping, Sequence
from types import MappingProxyType

from app.contracts.voice_platform import VoiceProfileRegistryContract
from app.schemas.constants.calls import NEUTRAL_WAIT_FILLER
from app.schemas.dto.voice import VoiceProfile
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.schemas.typings.voice.constrained_floats import VoiceSpeed, VoiceStability
from app.schemas.typings.voice.constrained_strings import (
    VoicePlatformVoiceId,
    VoiceTtsModelId,
)
from app.schemas.typings.voice.strings import VoiceWaitFiller
from app.utilities.localization.language_tags import base_language_code

FLASH_MODEL: VoiceTtsModelId = VoiceTtsModelId("eleven_flash_v2_5")
# ElevenLabs refuses an English agent on a v2.5 model (400 at agent
# creation): English takes the English-only low-latency model.
ENGLISH_FLASH_MODEL: VoiceTtsModelId = VoiceTtsModelId("eleven_flash_v2")
CONVERSATIONAL_MODEL: VoiceTtsModelId = VoiceTtsModelId("eleven_v3_conversational")
# Premade voices of the ElevenLabs library.
MATILDA: VoicePlatformVoiceId = VoicePlatformVoiceId("XrExE9yKIg1WjnnlVkGX")
SARAH: VoicePlatformVoiceId = VoicePlatformVoiceId("EXAVITQu4vr4xnSDxMaL")
JESSICA: VoicePlatformVoiceId = VoicePlatformVoiceId("cgSgspJ2msm6clMCkdW9")
LAURA: VoicePlatformVoiceId = VoicePlatformVoiceId("FGY2WhTYpPnrIDTdsKH5")
STEADY: VoiceStability = VoiceStability(0.6)
LIVELY: VoiceStability = VoiceStability(0.4)
WARM: VoiceStability = VoiceStability(0.45)
NATURAL_PACE: VoiceSpeed = VoiceSpeed(1.0)
BRISK_PACE: VoiceSpeed = VoiceSpeed(1.05)


def fillers(*texts: str) -> list[VoiceWaitFiller]:
    return [VoiceWaitFiller(text) for text in texts]


def steady_profile(wait_fillers: Sequence[VoiceWaitFiller]) -> VoiceProfile:
    """Matilda on the conversational v3 model, steady, at her natural pace."""

    return VoiceProfile(
        voice_id=MATILDA,
        tts_model=CONVERSATIONAL_MODEL,
        stability=STEADY,
        speed=NATURAL_PACE,
        wait_fillers=list(wait_fillers),
    )


def flash_profile(
    voice_id: VoicePlatformVoiceId,
    tts_model: VoiceTtsModelId,
    stability: VoiceStability,
    wait_fillers: Sequence[VoiceWaitFiller],
) -> VoiceProfile:
    """A low-latency voice, lively and a touch brisk."""

    return VoiceProfile(
        voice_id=voice_id,
        tts_model=tts_model,
        stability=stability,
        speed=BRISK_PACE,
        wait_fillers=list(wait_fillers),
    )


DEFAULT_VOICE_PROFILE: VoiceProfile = steady_profile([NEUTRAL_WAIT_FILLER])
VOICE_PROFILES: Mapping[str, VoiceProfile] = MappingProxyType(
    {
        "ka": steady_profile(fillers("ერთი წუთით…", "ახლავე ვნახავ…")),
        "ru": flash_profile(
            SARAH,
            FLASH_MODEL,
            WARM,
            fillers("Секунду…", "Минутку…", "Сейчас посмотрю…"),
        ),
        "uk": flash_profile(
            SARAH,
            FLASH_MODEL,
            WARM,
            fillers("Секунду…", "Хвилинку…", "Зараз подивлюся…"),
        ),
        "en": flash_profile(
            JESSICA,
            ENGLISH_FLASH_MODEL,
            LIVELY,
            fillers("One sec…", "Just a moment…", "Let me see…"),
        ),
        "fr": flash_profile(
            SARAH, FLASH_MODEL, WARM, fillers("Je vérifie…", "Un instant…")
        ),
        "it": flash_profile(
            SARAH,
            FLASH_MODEL,
            WARM,
            fillers("Un attimo…", "Un secondo…", "Vediamo un po'…"),
        ),
        # The second language of every new business in the USA.
        "es": flash_profile(
            SARAH,
            FLASH_MODEL,
            WARM,
            fillers("Un momento…", "Un segundo…", "Déjeme ver…"),
        ),
        "de": flash_profile(
            LAURA,
            FLASH_MODEL,
            WARM,
            fillers("Einen Moment…", "Sekunde…", "Ich schaue kurz nach…"),
        ),
        "he": steady_profile(fillers("רגע אחד…", "שנייה…")),
    }
)


class VoiceProfileRegistry(VoiceProfileRegistryContract):
    """The tuned voice of each language, read from `VOICE_PROFILES`."""

    def __init__(
        self,
        profiles: Mapping[str, VoiceProfile] = VOICE_PROFILES,
        default_profile: VoiceProfile = DEFAULT_VOICE_PROFILE,
    ) -> None:
        self._profiles: Mapping[str, VoiceProfile] = profiles
        self._default_profile: VoiceProfile = default_profile

    def get(self, language: LanguageTag) -> VoiceProfile:
        exact: VoiceProfile | None = self._profiles.get(str(language).lower())
        if exact is not None:
            return exact

        return self._profiles.get(base_language_code(language), self._default_profile)
