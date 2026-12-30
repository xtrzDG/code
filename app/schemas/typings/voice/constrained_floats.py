"""Keep abc order."""

from base_typed_float import BaseConstrainedTypedFloat


class VoiceAgentTemperature(BaseConstrainedTypedFloat):
    """
    How freely the voice agent's language model words its answers, from
    0.0 (always the most likely words) to 1.0; low for booking accuracy.
    """

    ge = 0.0
    le = 1.0


class VoiceSpeed(BaseConstrainedTypedFloat):
    """
    How fast a voice speaks, 1.0 being its natural pace: the voice
    platform's `speed`, which its agents accept from 0.7 to 1.2.
    """

    ge = 0.7
    le = 1.2


class VoiceStability(BaseConstrainedTypedFloat):
    """
    How steady a voice speaks, from 0.0 (lively, varied) to 1.0 (even,
    monotone): the voice platform's `stability`.
    """

    ge = 0.0
    le = 1.0


# Keep abc order for all non example types, if possible.
