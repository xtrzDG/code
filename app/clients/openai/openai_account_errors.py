"""Recognize account-wide failures without retaining SDK bodies or customer text."""

import openai

from app.schemas.exceptions.ai_account_errors import AiProviderAccountError


def check_openai_account(error: openai.APIStatusError) -> None:
    if error.status_code in {401, 402} or error.code in {
        "insufficient_quota",
        "organization_spend_limit_exceeded",
        "project_spend_limit_exceeded",
        "api_key_spend_limit_exceeded",
        "organization_usage_limit_exceeded",
        "credit_balance_exhausted",
        "billing_hard_limit_reached",
        "billing_not_active",
    }:
        raise AiProviderAccountError(
            "OpenAI rejected the platform credentials or spending limit "
            f"(HTTP {error.status_code})."
        ) from error
