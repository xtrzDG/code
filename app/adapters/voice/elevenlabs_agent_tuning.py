"""
How an ElevenLabs agent sounds and listens (R16-VOICE-TUNING): the voice
of each language, the speech recognition's keywords, the turn timeout, the
fillers said while an answer is late and the language presets that switch
the greeting, the voice and the fillers with the caller's language.
"""

from app.contracts.channel_clients import JsonObject
from app.schemas.constants.calls import NEUTRAL_WAIT_FILLER
from app.schemas.dto.spend_guard import VoiceCallLimits
from app.schemas.dto.voice import VoiceAgentSpec, VoiceGreeting, VoiceProfile
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.channels.language_codes import to_voice_platform_language

# The platform's one setting of recognition quality ("high").
ASR_QUALITY: str = "high"
# No dead air while the model is slow: when no answer is ready this long
# after the caller stopped speaking, the agent says one of its language's
# short fillers ("One sec…", `VoiceProfile.wait_fillers`, picked at random)
# and goes on waiting, at most MAX_SOFT_TIMEOUTS times for one answer
# (ElevenLabs' soft timeout). A tool's own wait is covered by the words
# the agent must say before it (`elevenlabs_tool_config`). At 0.8 seconds
# an ordinary first answer ("How are you?") already started with
# "One sec…": the model's usual answer time is above that.
SOFT_TIMEOUT_SECONDS: float = 1.5
MAX_SOFT_TIMEOUTS: int = 1


def tts_config(profile: VoiceProfile) -> JsonObject:
    """The voice, its speech model, its stability and its pace."""

    return {
        "voice_id": str(profile.voice_id),
        "model_id": str(profile.tts_model),
        "stability": float(profile.stability),
        "speed": float(profile.speed),
    }


def filler_messages(profile: VoiceProfile | None) -> JsonObject:
    """The first filler of a voice and the others said in its place."""

    if profile is None:
        # Without a voice for the default language: the neutral sound.
        return {
            "message": str(NEUTRAL_WAIT_FILLER),
            "additional_soft_timeout_messages": [],
        }

    first, *others = [str(filler) for filler in profile.wait_fillers]
    return {"message": first, "additional_soft_timeout_messages": others}


def find_profile(spec: VoiceAgentSpec, language: LanguageTag) -> VoiceProfile | None:
    for language_profile in spec.voice_profiles:
        if language_profile.language == language:
            return language_profile.profile

    return None


def asr_config(spec: VoiceAgentSpec) -> JsonObject:
    """High-quality recognition that listens for the business's own words."""

    config: JsonObject = {"quality": ASR_QUALITY}
    if spec.asr_keywords:
        config["keywords"] = [str(keyword) for keyword in spec.asr_keywords]

    return config


def turn_config(
    spec: VoiceAgentSpec, limits: VoiceCallLimits, profile: VoiceProfile | None
) -> JsonObject:
    """
    When the agent speaks to a silent caller again, when it hangs up, and
    the fillers it says while its own answer is late (SOFT_TIMEOUT_SECONDS):
    those of the default language's voice `profile`, a neutral sound
    without one.
    """

    return {
        # End-of-speech sensitivity is separate from nudging a silent caller.
        "turn_eagerness": "eager",
        "spelling_patience": "auto",
        "turn_timeout": int(spec.turn_timeout_seconds),
        "silence_end_call_timeout": int(limits.silence_end_seconds),
        "soft_timeout_config": {
            "timeout_seconds": SOFT_TIMEOUT_SECONDS,
            **filler_messages(profile),
            "randomize_fillers": True,
            "max_soft_timeouts_per_generation": MAX_SOFT_TIMEOUTS,
            "use_llm_generated_message": False,
            "disable_until_first_user_message": True,
        },
    }


def build_language_presets(spec: VoiceAgentSpec) -> JsonObject:
    """
    One preset for every language besides the default one (by the
    platform's code): its greeting as the first message, its voice and
    its fillers. A language with neither gets no preset.
    """

    default_code: str = to_voice_platform_language(spec.default_language)
    presets: JsonObject = {}
    greeting_languages: list[LanguageTag] = [item.language for item in spec.greetings]
    for language in [*spec.languages, *greeting_languages]:
        code: str = to_voice_platform_language(language)
        if code == default_code or code in presets:
            continue

        overrides: JsonObject = {}
        greeting: VoiceGreeting | None = find_language_greeting(spec, code)
        if greeting is not None:
            overrides["agent"] = {"first_message": str(greeting.text), "language": code}

        profile: VoiceProfile | None = find_profile(spec, language)
        if profile is not None:
            overrides["tts"] = tts_config(profile)
            overrides["turn"] = {"soft_timeout_config": filler_messages(profile)}

        if overrides:
            presets[code] = {"overrides": overrides}

    return presets


def find_language_greeting(spec: VoiceAgentSpec, code: str) -> VoiceGreeting | None:
    """The first greeting whose language has the platform's code `code`."""

    for greeting in spec.greetings:
        if to_voice_platform_language(greeting.language) == code:
            return greeting

    return None
