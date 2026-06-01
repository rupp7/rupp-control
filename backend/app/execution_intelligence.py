from __future__ import annotations

from statistics import mean
from typing import Any

from .models import (
    AgentRuntimeProfile,
    AlfonzoStatus,
    ExecutionModeSetting,
    ExecutionOptimizationRecommendation,
    ExecutionSettings,
    ExecutionStatus,
    ModelProvider,
    OllamaModelInfo,
)
from .ollama_client import OllamaClient
from .openai_provider import ensure_openai_settings, openai_status
from .storage import SQLiteStore
from .utils import new_id, now_iso


ROLE_AGENT_NAMES = {
    "alfonzo": {"Alfonzo - Boss Agent"},
    "critic": {"Critic / Risk Agent"},
    "research": {"Market Trends Agent", "Florida Local Business Scout", "Research Agent"},
    "drafting": {"Offer Strategy Agent", "Outreach Draft Agent", "Listing Draft Agent", "Content Strategy Agent"},
    "coding": {"Builder Agent"},
}


def ensure_execution_settings(store: SQLiteStore) -> ExecutionSettings:
    settings = store.get_execution_settings()
    if settings is not None:
        return settings
    settings = default_execution_settings()
    return store.save_execution_settings(settings)


def default_execution_settings() -> ExecutionSettings:
    return ExecutionSettings(updatedAt=now_iso())


def reset_execution_settings(store: SQLiteStore) -> ExecutionSettings:
    return store.save_execution_settings(default_execution_settings())


def optimize_for_machine(store: SQLiteStore) -> ExecutionSettings:
    settings = ensure_execution_settings(store)
    available_models = [model.name for model in OllamaClient().health().models]
    preferred = choose_best_local_model(available_models)
    return store.update_execution_settings(
        {
            "mode": "balanced",
            "alfonzoProvider": "ollama-local",
            "alfonzoModel": preferred,
            "criticProvider": "ollama-local",
            "criticModel": preferred,
            "researchProvider": "deterministic-local",
            "researchModel": "research-rules",
            "draftingProvider": "deterministic-local",
            "draftingModel": "draft-rules",
            "operationalProvider": "deterministic-local",
            "operationalModel": "operation-rules",
            "enableRealModelForAlfonzo": True,
            "enableRealModelForCritic": True,
            "enableRealModelForResearchAgents": False,
            "enableRealModelForDraftingAgents": False,
            "enableRealModelForOperationalAgents": False,
            "enableFallbackOnTimeout": True,
            "enableFallbackOnProviderError": True,
            "enableFallbackOnModelMissing": True,
            "maxConcurrentExecutions": 1,
            "alfonzoTimeoutSeconds": 90,
            "criticTimeoutSeconds": 60,
            "researchTimeoutSeconds": 45,
            "draftingTimeoutSeconds": 45,
            "operationalTimeoutSeconds": 20,
            "codingTimeoutSeconds": 90,
        }
    )


def choose_best_local_model(model_names: list[str]) -> str:
    preferred_order = ["llama3.1:8b", "llama3.2:3b", "qwen2.5-coder:7b"]
    for name in preferred_order:
        if name in model_names:
            return name
    return model_names[0] if model_names else "llama3.1:8b"


def classify_model_info(model: OllamaModelInfo, benchmark: dict[str, Any] | None = None) -> OllamaModelInfo:
    size = model.size or 0
    size_gb = size / 1_000_000_000 if size else 0
    if not size:
        size_category = "unknown"
    elif size_gb < 2:
        size_category = "tiny"
    elif size_gb < 5:
        size_category = "small"
    elif size_gb < 9:
        size_category = "medium"
    else:
        size_category = "large"

    lower_name = model.name.lower()
    recommended_for = ["summarization", "classification"]
    not_recommended_for: list[str] = []
    if "coder" in lower_name or "code" in lower_name:
        recommended_for = ["coding", "classification", "summarization"]
        not_recommended_for = ["executive_reasoning"]
    elif "llama" in lower_name:
        recommended_for = ["executive_reasoning", "research", "critique", "drafting", "summarization"]

    if size_category in {"tiny", "small"}:
        estimated_speed = "fast"
        fit = "excellent"
    elif size_category == "medium":
        estimated_speed = "moderate"
        fit = "good"
    elif size_category == "large":
        estimated_speed = "slow"
        fit = "poor"
    else:
        estimated_speed = "unknown"
        fit = "unknown"

    benchmark_update: dict[str, Any] = {}
    if benchmark:
        benchmark_update = {
            "lastBenchmarkedAt": benchmark.get("createdAt"),
            "lastBenchmarkDurationMs": benchmark.get("durationMs"),
            "lastBenchmarkSuccess": benchmark.get("success"),
        }
        duration = benchmark.get("durationMs")
        if isinstance(duration, int):
            if duration < 10_000:
                estimated_speed = "fast"
            elif duration < 30_000:
                estimated_speed = "moderate"
            elif duration < 60_000:
                estimated_speed = "slow"
            else:
                estimated_speed = "very_slow"

    return model.model_copy(
        update={
            "modelName": model.name,
            "sizeCategory": size_category,
            "estimatedSpeed": estimated_speed,
            "recommendedFor": recommended_for,
            "notRecommendedFor": not_recommended_for,
            "localHardwareFit": fit,
            "notes": _model_notes(model.name, size_category, estimated_speed, fit),
            **benchmark_update,
        }
    )


def role_for_agent(agent_name: str, division: str, task_type: str) -> str:
    if agent_name in ROLE_AGENT_NAMES["alfonzo"]:
        return "alfonzo"
    if agent_name in ROLE_AGENT_NAMES["critic"] or "risk" in agent_name.lower():
        return "critic"
    if agent_name in ROLE_AGENT_NAMES["coding"] or division == "Builder / Coding":
        return "coding"
    if agent_name in ROLE_AGENT_NAMES["drafting"] or "draft" in task_type.lower() or "offer" in task_type.lower():
        return "drafting"
    if agent_name in ROLE_AGENT_NAMES["research"] or division in {"Market Intelligence", "Local Business"}:
        return "research"
    return "operational"


def settings_for_role(settings: ExecutionSettings, role: str) -> dict[str, Any]:
    if role == "alfonzo":
        return {
            "provider": settings.alfonzoProvider,
            "model": settings.alfonzoModel,
            "enabled": settings.enableRealModelForAlfonzo,
            "timeout": settings.alfonzoTimeoutSeconds,
        }
    if role == "critic":
        return {
            "provider": settings.criticProvider,
            "model": settings.criticModel,
            "enabled": settings.enableRealModelForCritic,
            "timeout": settings.criticTimeoutSeconds,
        }
    if role == "research":
        return {
            "provider": settings.researchProvider,
            "model": settings.researchModel,
            "enabled": settings.enableRealModelForResearchAgents,
            "timeout": settings.researchTimeoutSeconds,
        }
    if role == "drafting":
        return {
            "provider": settings.draftingProvider,
            "model": settings.draftingModel,
            "enabled": settings.enableRealModelForDraftingAgents,
            "timeout": settings.draftingTimeoutSeconds,
        }
    if role == "coding":
        return {
            "provider": settings.codingProvider,
            "model": settings.codingModel,
            "enabled": settings.enableRealModelForCodingAgents,
            "timeout": settings.codingTimeoutSeconds,
        }
    return {
        "provider": settings.operationalProvider,
        "model": settings.operationalModel,
        "enabled": settings.enableRealModelForOperationalAgents,
        "timeout": settings.operationalTimeoutSeconds,
    }


def apply_mode_to_role(settings: ExecutionSettings, role: str, role_settings: dict[str, Any]) -> dict[str, Any]:
    mode = settings.mode
    adjusted = dict(role_settings)
    if mode == "fallback_only":
        adjusted["enabled"] = False
        adjusted["settingInfluence"] = "fallback_only mode disables all model calls."
        return adjusted
    if mode == "economy" and role not in {"alfonzo", "critic"}:
        adjusted["enabled"] = False
        adjusted["settingInfluence"] = "economy mode keeps non-executive/high-volume agents deterministic."
        return adjusted
    if mode == "balanced" and role in {"research", "drafting", "operational"} and not role_settings["enabled"]:
        adjusted["settingInfluence"] = "balanced mode keeps this role deterministic unless explicitly enabled."
        return adjusted
    if mode == "high_intelligence" and role in {"research", "drafting"}:
        adjusted["enabled"] = True
        adjusted["provider"] = "ollama-local"
        adjusted["model"] = settings.alfonzoModel
        adjusted["settingInfluence"] = "high_intelligence mode prefers local real-model execution for research and drafting when available."
        return adjusted
    if mode == "local_only" and adjusted["provider"].startswith("openai"):
        adjusted["enabled"] = False
        adjusted["provider"] = "deterministic-local"
        adjusted["model"] = settings.defaultModel
        adjusted["settingInfluence"] = "local_only mode blocks cloud providers."
        return adjusted
    adjusted["settingInfluence"] = f"{mode} mode with {role} role settings."
    return adjusted


def get_execution_status(store: SQLiteStore) -> ExecutionStatus:
    settings = ensure_execution_settings(store)
    providers = store.list_model_providers()
    db_status = store.get_database_status()
    health = OllamaClient().health()
    recent = store.list_agent_executions()[:50]
    durations = [execution.durationMs for execution in recent if execution.durationMs is not None]
    real_count = len([execution for execution in recent if execution.executionMode == "real_model"])
    fallback_count = len([execution for execution in recent if execution.executionMode == "deterministic_fallback"])
    timeout_count = len([execution for execution in recent if execution.status == "timed_out" or "timeout" in (execution.error or "").lower()])
    failure_count = len([execution for execution in recent if execution.status == "failed"])
    active_count = len([execution for execution in recent if execution.status not in {"completed", "failed", "timed_out", "fallback_completed"}])
    warnings: list[str] = []
    recommended_changes: list[str] = []
    recommended_mode: ExecutionModeSetting = "balanced"

    if not health.available:
        warnings.append("Ollama is disconnected. Real local model execution will fall back.")
        recommended_changes.append("Start Ollama before expecting real_model execution.")
        recommended_mode = "fallback_only"
    if health.available and not health.models:
        warnings.append("Ollama is running but no local models were found.")
        recommended_changes.append("Pull llama3.1:8b or qwen2.5-coder:7b before enabling real_model execution.")
    if timeout_count >= 2:
        warnings.append("Recent model timeouts detected.")
        recommended_changes.append("Use economy/fallback_only mode, lower concurrency, or select a smaller model.")
        recommended_mode = "economy"
    if settings.mode == "high_intelligence":
        recommended_changes.append("High intelligence mode is slower on a 16GB MacBook. Keep concurrency at 1.")
    if settings.mode == "fallback_only":
        recommended_changes.append("Fallback-only mode is ideal for UI/workflow testing but not model quality checks.")

    return ExecutionStatus(
        currentMode=settings.mode,
        ollamaConnected=health.available,
        databaseConnected=db_status.databaseConnected,
        schemaVersion=db_status.schemaVersion,
        databaseWarningCount=len(db_status.warnings),
        availableOllamaModels=[classify_model_info(model) for model in health.models],
        configuredProviders=providers,
        activeExecutions=active_count,
        recentRealModelCount=real_count,
        recentFallbackCount=fallback_count,
        recentTimeoutCount=timeout_count,
        recentFailureCount=failure_count,
        averageExecutionDurationMs=int(mean(durations)) if durations else None,
        lastExecutionAt=recent[0].completedAt or recent[0].startedAt if recent else None,
        recommendedMode=recommended_mode,
        recommendedChanges=recommended_changes or ["Balanced mode is the best default for this machine."],
        warnings=warnings,
        healthSummary=_health_summary(settings.mode, health.available, real_count, fallback_count, timeout_count),
    )


def get_alfonzo_status(store: SQLiteStore) -> AlfonzoStatus:
    settings = ensure_execution_settings(store)
    openai_settings = ensure_openai_settings(store)
    openai = openai_status(store)
    ollama = OllamaClient().health()
    role_settings = apply_mode_to_role(settings, "alfonzo", settings_for_role(settings, "alfonzo"))
    cloud_allowed = (
        settings.mode not in {"local_only", "fallback_only"}
        and openai_settings.enabled
        and openai_settings.allowCloudForAlfonzo
        and openai.apiKeyPresent
    )
    local_allowed = settings.mode != "fallback_only"

    provider = str(role_settings["provider"])
    model = str(role_settings["model"])
    profile = next((item for item in store.list_runtime_profiles() if item.agentName == "Alfonzo - Boss Agent"), None)
    fallback_model = profile.fallbackModel if profile else settings.defaultModel
    enabled = bool(role_settings["enabled"])
    setting_influence = role_settings.get("settingInfluence")
    provider_health = "connected"
    fallback_active = False
    fallback_reason = None
    execution_mode = "real_model"
    route_reason = f"Alfonzo status calculated from {settings.mode} execution settings."

    if cloud_allowed:
        provider = "openai-cloud"
        model = openai_settings.alfonzoModel
        provider_health = openai.status
        route_reason = "OpenAI cloud is configured, enabled, allowed for Alfonzo, and execution mode permits cloud."
    elif not enabled:
        provider = "deterministic-local"
        model = fallback_model
        provider_health = "connected"
        fallback_active = True
        fallback_reason = setting_influence or "Real-model execution is disabled for Alfonzo."
        execution_mode = "deterministic_fallback"
    elif provider == "ollama-local":
        provider_health = "connected" if ollama.available else ollama.status
        available_models = [item.name for item in ollama.models]
        if not ollama.available:
            provider = "deterministic-local"
            model = fallback_model
            fallback_active = True
            fallback_reason = "Ollama is disconnected."
            execution_mode = "deterministic_fallback"
        elif model not in available_models:
            provider = "deterministic-local"
            model = fallback_model
            fallback_active = True
            fallback_reason = f"Configured Alfonzo model is missing. Available models: {', '.join(available_models) or 'none'}."
            execution_mode = "deterministic_fallback"
    elif provider == "openai-cloud":
        provider_health = openai.status
        if not cloud_allowed:
            provider = "deterministic-local"
            model = fallback_model
            fallback_active = True
            fallback_reason = "OpenAI is not configured/enabled/allowed for Alfonzo, or current mode blocks cloud."
            execution_mode = "deterministic_fallback"
    elif provider == "deterministic-local":
        fallback_active = True
        fallback_reason = "Alfonzo is configured for deterministic local runtime."
        execution_mode = "deterministic_fallback"
        provider_health = "connected"

    last = next((item for item in store.list_agent_executions() if item.agentName == "Alfonzo - Boss Agent"), None)
    recommended_action = "Alfonzo can use the selected runtime."
    if fallback_active:
        recommended_action = "Switch out of fallback_only, start Ollama, select an installed local model, or configure/enable OpenAI if you want real_model execution."
    elif provider == "openai-cloud":
        recommended_action = "Cloud routing is allowed for Alfonzo. Approval gates still control external actions."
    elif provider == "ollama-local":
        recommended_action = "Ollama is available for Alfonzo. If runs are slow, use balanced or fallback_only mode."

    return AlfonzoStatus(
        currentExecutionMode=execution_mode,
        selectedProvider=provider,
        selectedModel=model,
        providerHealth=provider_health,
        realModelEnabled=not fallback_active,
        fallbackActive=fallback_active,
        fallbackReason=fallback_reason,
        lastExecutionMode=last.executionMode if last else None,
        lastExecutionDurationMs=last.durationMs if last else None,
        lastError=last.error if last else None,
        cloudAllowed=cloud_allowed,
        localAllowed=local_allowed,
        currentMode=settings.mode,
        routeReason=route_reason,
        settingInfluence=setting_influence,
        recommendedAction=recommended_action,
        updatedAt=now_iso(),
    )


def generate_execution_recommendations(store: SQLiteStore) -> list[ExecutionOptimizationRecommendation]:
    status = get_execution_status(store)
    now = now_iso()
    rows: list[ExecutionOptimizationRecommendation] = [
        ExecutionOptimizationRecommendation(
            id=new_id(),
            title="Use balanced mode for normal operations",
            recommendation="Keep Alfonzo and Critic eligible for Ollama, while high-volume operational agents stay deterministic.",
            reason="This 16GB MacBook benefits from selective real-model use instead of making every step call Ollama.",
            priority="medium",
            relatedSetting="mode",
            expectedImpact="stability",
            createdAt=now,
        ),
        ExecutionOptimizationRecommendation(
            id=new_id(),
            title="Use fallback_only for fast workflow testing",
            recommendation="Switch to fallback_only before testing UI flows or orchestrator plumbing.",
            reason="It avoids slow local model calls while preserving mission, routing, and approval behavior.",
            priority="low",
            relatedSetting="mode",
            expectedImpact="speed",
            createdAt=now,
        ),
    ]
    if not status.ollamaConnected:
        rows.append(
            ExecutionOptimizationRecommendation(
                id=new_id(),
                title="Start Ollama for real local execution",
                recommendation="Run Ollama locally before expecting Alfonzo to show real_model execution.",
                reason="The provider health check is disconnected.",
                priority="high",
                relatedProvider="ollama-local",
                expectedImpact="quality",
                createdAt=now,
            )
        )
    if not status.availableOllamaModels:
        rows.append(
            ExecutionOptimizationRecommendation(
                id=new_id(),
                title="Install a practical local model",
                recommendation="Pull llama3.1:8b for general reasoning or qwen2.5-coder:7b for coding-oriented work.",
                reason="No local Ollama model is available to execute.",
                priority="high",
                relatedProvider="ollama-local",
                expectedImpact="quality",
                createdAt=now,
            )
        )
    if status.recentTimeoutCount > 0:
        rows.append(
            ExecutionOptimizationRecommendation(
                id=new_id(),
                title="Recent timeout pressure",
                recommendation="Use a smaller model, increase the timeout for Alfonzo, or switch to economy mode.",
                reason=f"{status.recentTimeoutCount} recent execution(s) timed out or reported timeout errors.",
                priority="medium",
                relatedSetting="alfonzoTimeoutSeconds",
                expectedImpact="reliability",
                createdAt=now,
            )
        )
    for row in rows:
        store.save_execution_recommendation(row)
    return rows


def provider_status(providers: list[ModelProvider], provider_id: str) -> str:
    provider = next((candidate for candidate in providers if candidate.id == provider_id), None)
    return provider.status if provider else "not_configured"


def _health_summary(mode: str, ollama_available: bool, real_count: int, fallback_count: int, timeout_count: int) -> str:
    provider_state = "Ollama connected" if ollama_available else "Ollama disconnected"
    return (
        f"Mode {mode}. {provider_state}. Recent executions: "
        f"{real_count} real model, {fallback_count} fallback, {timeout_count} timeout signal(s)."
    )


def _model_notes(model_name: str, size_category: str, speed: str, fit: str) -> str:
    return f"{model_name} is classified as {size_category}; expected speed {speed}; 16GB MacBook fit {fit}."
