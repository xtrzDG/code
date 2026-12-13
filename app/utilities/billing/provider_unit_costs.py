"""Planning estimates provided by Danya for the US launch, 2026-12-12, in USD.

The voice minute includes ElevenLabs, the voice model and the carrier. These
estimates are independent of billed usage and of prices agreed with customers.
"""

from decimal import Decimal

VOICE_USD_PER_MINUTE = Decimal("0.080") + Decimal("0.008") + Decimal("0.0085")
CHAT_USD_PER_DIALOG = Decimal("0.008")
NUMBER_USD_PER_MONTH = Decimal("1.15")
PAYMENT_FEE_FRACTION = Decimal("0.029")
PAYMENT_FEE_USD = Decimal("0.30")
