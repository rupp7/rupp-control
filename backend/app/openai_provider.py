from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from .cost_governance import estimate_cost
from .models import OpenAIProviderSettings, OpenAIProviderSettingsPatch, OpenAIProviderStatus
from .openai_keychain import get_openai_api_key, keychain_status
from .storage import SQLiteStore
from .utils import now_iso

OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"


class OpenAIProviderError(Exception):
    def __init__(self, message: str, category: str = "provider_error") -> None:
        super().__init__(message)
        self.category = category


def ensure_openai_settings(store: SQLiteStore) -> OpenAIProviderSettings:
    settings = store.get_openai_settings()
    if settings is not None:
        return settings
    return store.save_openai_settings(
        OpenAIProviderSettings(
            enabled=True,
            allowCloudForAlfonzo=True,
            allowCloudForCritic=True,
            defaultModel="gpt-5.1-mini",
            alfonzoModel="gpt-5.1-mini",
            criticModel="gpt-5.1-mini",
            updatedAt=now_iso(),
        )
    )


def update_openai_settings(store: SQLiteStore, patch: OpenAIProviderSettingsPatch) -> OpenAIProviderSettings:
    return store.update_openai_settings(patch)


def openai_status(store: SQLiteStore) -> OpenAIProviderStatus:
    settings = ensure_openai_settings(store)
    key_status = keychain_status()
    api_key_present = key_status.stored
    if not api_key_present:
        status = "not_configured"
        detail = "No OpenAI key is configured. Set OPENAI_API_KEY or store a key in macOS Keychain. Cloud calls are disabled."
    elif not settings.enabled:
        status = "disabled"
        detail = f"OpenAI key source: {key_status.source}. Provider is disabled in Mission Control."
    else:
        status = "enabled"
        detail = f"OpenAI provider is enabled with key source: {key_status.source}. Use the test endpoint to verify connectivity."
    return OpenAIProviderStatus(
        status=status,
        enabled=settings.enabled,
        configured=api_key_present,
        apiKeyPresent=api_key_present,
        defaultModel=settings.defaultModel,
        alfonzoModel=settings.alfonzoModel,
        criticModel=settings.criticModel,
        detail=detail,
    )


def test_openai_provider(store: SQLiteStore) -> OpenAIProviderStatus:
    settings = ensure_openai_settings(store)
    base = openai_status(store)
    if not base.apiKeyPresent or not settings.enabled:
        return base
    try:
        result = generate_openai_response("Reply with exactly: OK", settings.defaultModel, timeout_seconds=20, max_output_tokens=20)
        input_tokens, output_tokens, _total, estimated_cost, _reason = estimate_cost(
            store,
            "openai-cloud",
            result["model"],
            result.get("inputCharacters", 0),
            result.get("outputCharacters", 0),
        )
        return base.model_copy(
            update={
                "status": "connected",
                "detail": "OpenAI test request completed successfully.",
                "lastTestedAt": result["completedAt"],
                "lastDurationMs": result["durationMs"],
                "lastModel": result["model"],
                "inputTokenEstimate": input_tokens,
                "outputTokenEstimate": output_tokens,
                "estimatedCostUsd": estimated_cost,
            }
        )
    except OpenAIProviderError as error:
        return base.model_copy(update={"status": "error", "detail": str(error), "errorCategory": error.category, "lastTestedAt": now_iso()})


def generate_openai_response(prompt: str, model: str, system_prompt: str | None = None, timeout_seconds: int = 60, max_output_tokens: int = 700) -> dict:
    api_key = get_openai_api_key()
    if not api_key:
        raise OpenAIProviderError("No OpenAI key is configured. Set OPENAI_API_KEY or store one in macOS Keychain.", "missing_api_key")
    input_text = prompt if not system_prompt else f"{system_prompt}\n\nUser task:\n{prompt}"
    payload = json.dumps({"model": model, "input": input_text, "max_output_tokens": max_output_tokens}).encode("utf-8")
    request = urllib.request.Request(
        OPENAI_RESPONSES_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    started = time.perf_counter()
    started_at = now_iso()
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        category = "provider_error"
        if error.code == 401:
            category = "authentication_error"
        elif error.code == 429:
            category = "rate_limited"
        elif error.code == 404:
            category = "model_not_allowed"
        raise OpenAIProviderError(f"OpenAI HTTP {error.code}: {detail}", category) from error
    except TimeoutError as error:
        raise OpenAIProviderError("OpenAI request timed out.", "timeout") from error
    except OSError as error:
        raise OpenAIProviderError(f"OpenAI provider error: {error}", "provider_error") from error

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        raise OpenAIProviderError("OpenAI returned an invalid JSON response.", "invalid_response") from error
    output_text = _extract_response_text(data)
    if not output_text:
        raise OpenAIProviderError("OpenAI response did not include usable output text.", "invalid_response")
    completed_at = now_iso()
    return {
        "model": model,
        "output": output_text,
        "durationMs": int((time.perf_counter() - started) * 1000),
        "startedAt": started_at,
        "completedAt": completed_at,
        "inputCharacters": len(input_text),
        "outputCharacters": len(output_text),
        "rawStatus": data.get("status", "unknown"),
    }


def _extract_response_text(data: dict) -> str:
    if isinstance(data.get("output_text"), str):
        return data["output_text"]
    chunks: list[str] = []
    for item in data.get("output", []) or []:
        for content in item.get("content", []) or []:
            text = content.get("text")
            if isinstance(text, str):
                chunks.append(text)
    return "\n".join(chunks).strip()
