from __future__ import annotations

import json
import os
import socket
import time
from dataclasses import dataclass
from typing import Any
from urllib import error, request

from .models import OllamaBenchmarkResult, OllamaHealthResponse, OllamaModelInfo
from .utils import now_iso


DEFAULT_OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "llama3.2:3b")
DEFAULT_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "3"))
DEFAULT_GENERATION_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_GENERATION_TIMEOUT_SECONDS", "60"))


@dataclass
class OllamaGenerateResult:
    model: str
    output: str
    detail: str
    duration_ms: int
    prompt_characters: int
    output_characters: int
    error_category: str | None = None


class OllamaError(RuntimeError):
    def __init__(self, message: str, category: str) -> None:
        super().__init__(message)
        self.category = category


class OllamaClient:
    def __init__(self, base_url: str = DEFAULT_OLLAMA_BASE_URL, timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def health(self) -> OllamaHealthResponse:
        try:
            models = self.list_models()
            return OllamaHealthResponse(
                status="connected",
                baseUrl=self.base_url,
                available=True,
                models=models,
                detail=f"Ollama responded at {self.base_url} with {len(models)} available model(s).",
            )
        except OllamaError as error_message:
            return OllamaHealthResponse(
                status="disconnected",
                baseUrl=self.base_url,
                available=False,
                detail=str(error_message),
            )

    def list_models(self) -> list[OllamaModelInfo]:
        payload = self._request_json("/api/tags")
        rows = payload.get("models", [])
        models = []
        for row in rows:
            models.append(
                OllamaModelInfo(
                    name=row.get("name", "unknown"),
                    modelName=row.get("name", "unknown"),
                    size=row.get("size"),
                    modifiedAt=row.get("modified_at"),
                )
            )
        return models

    def generate(self, prompt: str, model: str | None = None, system_prompt: str | None = None, timeout_seconds: int | None = None) -> OllamaGenerateResult:
        started = time.perf_counter()
        models = self.list_models()
        resolved_model = self._resolve_model_name(model, models)
        generation_timeout = timeout_seconds or DEFAULT_GENERATION_TIMEOUT_SECONDS
        request_body: dict[str, Any] = {
            "model": resolved_model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            request_body["system"] = system_prompt
        payload = self._request_json(
            "/api/generate",
            method="POST",
            body=request_body,
            timeout_seconds=generation_timeout,
        )
        output = str(payload.get("response", "")).strip()
        if not output:
            raise OllamaError("Ollama returned an empty response.", "invalid_response")
        duration_ms = int((time.perf_counter() - started) * 1000)
        return OllamaGenerateResult(
            model=resolved_model,
            output=output,
            detail=f"Ollama generated a response using {resolved_model}.",
            duration_ms=duration_ms,
            prompt_characters=len(prompt),
            output_characters=len(output),
        )

    def benchmark(self, model: str, prompt: str, timeout_seconds: int) -> OllamaBenchmarkResult:
        created_at = now_iso()
        try:
            result = self.generate(prompt=prompt, model=model, timeout_seconds=timeout_seconds)
            return OllamaBenchmarkResult(
                model=result.model,
                durationMs=result.duration_ms,
                success=True,
                outputPreview=result.output[:240],
                promptCharacters=result.prompt_characters,
                outputCharacters=result.output_characters,
                recommendation=_benchmark_recommendation(result.duration_ms),
                createdAt=created_at,
            )
        except OllamaError as exc:
            return OllamaBenchmarkResult(
                model=model,
                success=False,
                error=str(exc),
                errorCategory=exc.category,
                promptCharacters=len(prompt),
                recommendation=_benchmark_error_recommendation(exc.category),
                createdAt=created_at,
            )

    def _resolve_model_name(self, requested_model: str | None, models: list[OllamaModelInfo]) -> str:
        available_names = [model.name for model in models]
        if requested_model and requested_model in available_names:
            return requested_model
        if requested_model and requested_model not in available_names:
            raise OllamaError(f"Ollama model '{requested_model}' is not installed locally.", "model_not_found")
        if DEFAULT_OLLAMA_MODEL in available_names:
            return DEFAULT_OLLAMA_MODEL
        if models:
            return models[0].name
        raise OllamaError("Ollama is reachable but no local models are available. Pull a model before execution.", "model_not_found")

    def _request_json(
        self,
        path: str,
        method: str = "GET",
        body: dict[str, Any] | None = None,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        http_request = request.Request(
            url,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        try:
            with request.urlopen(http_request, timeout=timeout_seconds or self.timeout_seconds) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore") if exc.fp else str(exc)
            category = "model_not_found" if exc.code == 404 else "provider_error"
            raise OllamaError(f"Ollama request failed with HTTP {exc.code}: {detail}", category) from exc
        except error.URLError as exc:
            reason = exc.reason
            if isinstance(reason, ConnectionRefusedError):
                raise OllamaError(f"Ollama is not running at {self.base_url}. Start Ollama and try again.", "ollama_not_running") from exc
            if isinstance(reason, socket.timeout):
                raise OllamaError(f"Ollama request timed out after {timeout_seconds or self.timeout_seconds} seconds.", "timeout") from exc
            raise OllamaError(f"Ollama is unreachable at {self.base_url}: {reason}", "provider_error") from exc
        except socket.timeout as exc:
            raise OllamaError(f"Ollama request timed out after {timeout_seconds or self.timeout_seconds} seconds.", "timeout") from exc
        except json.JSONDecodeError as exc:
            raise OllamaError("Ollama returned an invalid JSON response.", "invalid_response") from exc


def _benchmark_recommendation(duration_ms: int) -> str:
    if duration_ms < 10_000:
        return "Fast enough for frequent local tasks."
    if duration_ms < 30_000:
        return "Usable for Alfonzo, Critic, research, and drafting. Keep concurrency low."
    if duration_ms < 60_000:
        return "Slow. Use selectively for high-value reasoning and keep operational agents deterministic."
    return "Very slow on this machine. Prefer fallback/economy unless quality is worth the wait."


def _benchmark_error_recommendation(category: str) -> str:
    if category == "ollama_not_running":
        return "Start Ollama before benchmarking or expecting real_model execution."
    if category == "model_not_found":
        return "Pull or select an installed model."
    if category == "timeout":
        return "Use a smaller model, lower system load, or increase timeout carefully."
    return "Check Ollama logs/provider health before using this model."
