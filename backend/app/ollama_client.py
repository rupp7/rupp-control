from __future__ import annotations

import json
import os
import socket
from dataclasses import dataclass
from typing import Any
from urllib import error, request

from .models import OllamaHealthResponse, OllamaModelInfo


DEFAULT_OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "llama3.2:3b")
DEFAULT_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "3"))
DEFAULT_GENERATION_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_GENERATION_TIMEOUT_SECONDS", "60"))


@dataclass
class OllamaGenerateResult:
    model: str
    output: str
    detail: str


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
        except RuntimeError as error_message:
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
                    size=row.get("size"),
                    modifiedAt=row.get("modified_at"),
                )
            )
        return models

    def generate(self, prompt: str, model: str | None = None, system_prompt: str | None = None, timeout_seconds: int | None = None) -> OllamaGenerateResult:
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
            raise RuntimeError("Ollama returned an empty response.")
        return OllamaGenerateResult(
            model=resolved_model,
            output=output,
            detail=f"Ollama generated a response using {resolved_model}.",
        )

    def _resolve_model_name(self, requested_model: str | None, models: list[OllamaModelInfo]) -> str:
        available_names = [model.name for model in models]
        if requested_model and requested_model in available_names:
            return requested_model
        if DEFAULT_OLLAMA_MODEL in available_names:
            return DEFAULT_OLLAMA_MODEL
        if models:
            return models[0].name
        raise RuntimeError("Ollama is reachable but no local models are available. Pull a model before execution.")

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
            raise RuntimeError(f"Ollama request failed with HTTP {exc.code}: {detail}") from exc
        except error.URLError as exc:
            reason = exc.reason
            if isinstance(reason, ConnectionRefusedError):
                raise RuntimeError(f"Ollama is not running at {self.base_url}. Start Ollama and try again.") from exc
            raise RuntimeError(f"Ollama is unreachable at {self.base_url}: {reason}") from exc
        except socket.timeout as exc:
            raise RuntimeError(f"Ollama request timed out after {timeout_seconds or self.timeout_seconds} seconds.") from exc
