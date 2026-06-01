from __future__ import annotations

import json
import threading
import time

from .cost_governance import CostCheckRequest, check_cost, record_usage
from .models import AgentExecutionRequest, AgentExecutionResult, CostDecision, ModelRouteRequest
from .execution_intelligence import ensure_execution_settings
from .ollama_client import DEFAULT_GENERATION_TIMEOUT_SECONDS, OllamaClient, OllamaError
from .openai_provider import OpenAIProviderError, generate_openai_response
from .runtime import route_model
from .storage import SQLiteStore
from .utils import new_id, now_iso

_EXECUTION_LOCK = threading.Lock()
_ACTIVE_EXECUTIONS = 0


def execute_agent(store: SQLiteStore, payload: AgentExecutionRequest) -> AgentExecutionResult:
    global _ACTIVE_EXECUTIONS
    started_at = now_iso()
    started_clock = time.perf_counter()
    settings = ensure_execution_settings(store)
    route = route_model(
        store,
        ModelRouteRequest(
            agentName=payload.agentName,
            taskType=payload.taskType,
            riskLevel=payload.riskLevel,
            costSensitivity=_cost_sensitivity_for_division(payload.division),
            requiredCapabilities=payload.requiredCapabilities,
        ),
    )
    timeout_seconds = route.timeoutSeconds or DEFAULT_GENERATION_TIMEOUT_SECONDS
    prompt = _truncate(payload.prompt, settings.maxPromptCharacters)
    input_payload = {
        "prompt": prompt,
        "context": payload.context,
        "riskLevel": payload.riskLevel,
        "requiredCapabilities": payload.requiredCapabilities,
    }
    input_preview = _preview(prompt, 360)

    if route.executionMode in {"blocked_missing_provider", "blocked_cost_governance", "blocked_real_data_required"}:
        return _save_failed_result(
            store,
            payload,
            started_at,
            started_clock,
            input_payload,
            input_preview,
            route,
            route.warning or route.reason,
            "failed",
            timeout_seconds,
        )

    if route.selectedProvider in {"ollama-local", "openai-cloud"}:
        cost_decision = None
        if route.selectedProvider == "openai-cloud":
            live_gate = _live_pilot_cloud_gate(store, payload, route.selectedModel)
            if live_gate is not None:
                return _save_fallback_result(
                    store,
                    payload,
                    started_at,
                    started_clock,
                    input_payload,
                    input_preview,
                    f"{route.reason} {live_gate.reason}",
                    live_gate.reason,
                    "live_pilot_cloud_budget",
                    route.settingInfluence,
                    timeout_seconds,
                    settings.maxOutputCharacters,
                    route.modelRole,
                    live_gate.decision,
                    live_gate.estimatedCostUsd,
                )
            cost_decision = check_cost(
                store,
                CostCheckRequest(
                    provider=route.selectedProvider,
                    model=route.selectedModel,
                    agentName=payload.agentName,
                    taskType=payload.taskType,
                    inputCharacters=len(prompt),
                    outputCharacters=_openai_output_budget(settings.maxOutputCharacters, store),
                ),
            )
            if cost_decision.decision in {"blocked_budget_exceeded", "approval_required"}:
                return _save_fallback_result(
                    store,
                    payload,
                    started_at,
                    started_clock,
                    input_payload,
                    input_preview,
                    f"{route.reason} Cost governance blocked OpenAI execution: {cost_decision.reason}",
                    cost_decision.reason,
                    "cost_governance_block",
                    route.settingInfluence,
                    timeout_seconds,
                    settings.maxOutputCharacters,
                    route.modelRole,
                    cost_decision.decision,
                    cost_decision.estimatedCostUsd,
                )
        with _EXECUTION_LOCK:
            if _ACTIVE_EXECUTIONS >= settings.maxConcurrentExecutions:
                return _save_fallback_result(
                    store,
                    payload,
                    started_at,
                    started_clock,
                    input_payload,
                    input_preview,
                    route.reason,
                    f"Concurrency limit reached ({settings.maxConcurrentExecutions}); execution used deterministic fallback.",
                    "concurrency_limit",
                    route.settingInfluence,
                    timeout_seconds,
                    settings.maxOutputCharacters,
                    route.modelRole,
                    route.costDecision,
                    route.estimatedCostUsd,
                )
            _ACTIVE_EXECUTIONS += 1
        try:
            if route.selectedProvider == "ollama-local":
                response = OllamaClient().generate(
                    prompt=prompt,
                    model=route.selectedModel,
                    system_prompt=_system_prompt(payload.agentName, payload.taskType),
                    timeout_seconds=timeout_seconds,
                )
                text = _truncate(response.output, settings.maxOutputCharacters)
                selected_model = response.model
            else:
                prompt = _compact_prompt(prompt, payload, store)
                input_payload["prompt"] = prompt
                input_preview = _preview(prompt, 360)
                response_data = generate_openai_response(
                    prompt=prompt,
                    model=route.selectedModel,
                    system_prompt=_system_prompt(payload.agentName, payload.taskType),
                    timeout_seconds=timeout_seconds,
                    max_output_tokens=max(32, int(_openai_output_budget(settings.maxOutputCharacters, store) / 4)),
                )
                text = _truncate(response_data["output"], _openai_output_budget(settings.maxOutputCharacters, store))
                selected_model = response_data["model"]
            completed_at = now_iso()
            duration_ms = int((time.perf_counter() - started_clock) * 1000)
            usage_entry = record_usage(
                store,
                provider=route.selectedProvider,
                model=selected_model,
                agent_name=payload.agentName,
                division=payload.division,
                task_type=payload.taskType,
                input_characters=len(prompt),
                output_characters=len(text),
                duration_ms=duration_ms,
                status="completed",
                mission_plan_id=payload.missionPlanId,
                mission_step_id=payload.missionStepId,
                run_cycle_id=str(payload.context.get("runCycleId")) if payload.context.get("runCycleId") else None,
            )
            result = AgentExecutionResult(
                id=new_id(),
                agentName=payload.agentName,
                division=payload.division,
                taskType=payload.taskType,
                input=input_payload,
                inputPreview=input_preview,
                output=_output_payload(text, payload.context, route.executionMode),
                outputPreview=_preview(text, 360),
                executionMode=route.executionMode,
                selectedProvider=route.selectedProvider,
                selectedModel=selected_model,
                fallbackUsed=route.fallbackUsed,
                routeReason=route.reason,
                settingInfluence=route.settingInfluence,
                startedAt=started_at,
                completedAt=completed_at,
                durationMs=duration_ms,
                timeoutSeconds=timeout_seconds,
                modelRole=route.modelRole,
                costDecision=cost_decision.decision if cost_decision else route.costDecision,
                estimatedCostUsd=usage_entry.estimatedCostUsd,
                usageLedgerEntryId=usage_entry.id,
                status="completed",
                missionPlanId=payload.missionPlanId,
                missionStepId=payload.missionStepId,
                createdAt=started_at,
            )
            return store.save_agent_execution(result)
        except (OllamaError, OpenAIProviderError) as error:
            category = error.category
            provider_label = "Ollama" if route.selectedProvider == "ollama-local" else "OpenAI"
            if _fallback_allowed(settings, category):
                return _save_fallback_result(
                    store,
                    payload,
                    started_at,
                    started_clock,
                    input_payload,
                    input_preview,
                    route.reason + f" {provider_label} execution failed: {error}. Falling back to deterministic local execution.",
                    str(error),
                    category,
                    route.settingInfluence,
                    timeout_seconds,
                    settings.maxOutputCharacters,
                    route.modelRole,
                    route.costDecision,
                    route.estimatedCostUsd,
                )
            return _save_failed_result(
                store,
                payload,
                started_at,
                started_clock,
                input_payload,
                input_preview,
                route,
                str(error),
                "timed_out" if category == "timeout" else "failed",
                timeout_seconds,
            )
        finally:
            with _EXECUTION_LOCK:
                _ACTIVE_EXECUTIONS = max(0, _ACTIVE_EXECUTIONS - 1)

    if route.selectedProvider == "deterministic-local":
        text = _truncate(_deterministic_output(payload.agentName, payload.taskType, prompt, payload.context), settings.maxOutputCharacters)
        completed_at = now_iso()
        duration_ms = int((time.perf_counter() - started_clock) * 1000)
        result = AgentExecutionResult(
            id=new_id(),
            agentName=payload.agentName,
            division=payload.division,
            taskType=payload.taskType,
            input=input_payload,
            inputPreview=input_preview,
            output=_output_payload(text, payload.context, route.executionMode),
            outputPreview=_preview(text, 360),
            executionMode=route.executionMode,
            selectedProvider="deterministic-local",
            selectedModel=route.selectedModel,
            fallbackUsed=True,
            fallbackReason=route.warning,
            routeReason=route.reason,
            settingInfluence=route.settingInfluence,
            startedAt=started_at,
            completedAt=completed_at,
            durationMs=duration_ms,
            timeoutSeconds=timeout_seconds,
            modelRole=route.modelRole,
            costDecision=route.costDecision,
            estimatedCostUsd=route.estimatedCostUsd,
            status="completed",
            missionPlanId=payload.missionPlanId,
            missionStepId=payload.missionStepId,
            createdAt=started_at,
        )
        return store.save_agent_execution(result)

    placeholder_text = (
        f"{payload.agentName} has no live execution provider for '{payload.taskType}'. "
        "Mission Control stayed in placeholder mode and did not call an external or paid model."
    )
    result = AgentExecutionResult(
        id=new_id(),
        agentName=payload.agentName,
        division=payload.division,
        taskType=payload.taskType,
        input=input_payload,
        inputPreview=input_preview,
        output=_output_payload(placeholder_text, payload.context, "placeholder"),
        outputPreview=_preview(placeholder_text, 360),
        executionMode="placeholder",
        selectedProvider=route.selectedProvider,
        selectedModel=route.selectedModel,
        fallbackUsed=route.fallbackUsed,
        routeReason=route.reason,
        settingInfluence=route.settingInfluence,
        startedAt=started_at,
        completedAt=now_iso(),
        durationMs=int((time.perf_counter() - started_clock) * 1000),
        timeoutSeconds=timeout_seconds,
        modelRole=route.modelRole,
        costDecision=route.costDecision,
        estimatedCostUsd=route.estimatedCostUsd,
        status="completed",
        missionPlanId=payload.missionPlanId,
        missionStepId=payload.missionStepId,
        createdAt=started_at,
    )
    return store.save_agent_execution(result)


def _save_fallback_result(
    store: SQLiteStore,
    payload: AgentExecutionRequest,
    started_at: str,
    started_clock: float,
    input_payload: dict,
    input_preview: str,
    route_reason: str,
    provider_error: str,
    fallback_reason: str,
    setting_influence: str | None,
    timeout_seconds: int,
    max_output_characters: int,
    model_role=None,
    cost_decision: str | None = None,
    estimated_cost_usd: float | None = None,
) -> AgentExecutionResult:
    text = _truncate(_deterministic_output(payload.agentName, payload.taskType, str(input_payload.get("prompt", "")), payload.context), max_output_characters)
    completed_at = now_iso()
    duration_ms = int((time.perf_counter() - started_clock) * 1000)
    live_settings = store.get_live_operations_settings()
    execution_mode = "deterministic_emergency_fallback" if live_settings and live_settings.mode in {"guided_live", "live_safe", "live_pilot"} else "deterministic_fallback"
    result = AgentExecutionResult(
        id=new_id(),
        agentName=payload.agentName,
        division=payload.division,
        taskType=payload.taskType,
        input=input_payload,
        inputPreview=input_preview,
        output=_output_payload(text, payload.context, execution_mode),
        outputPreview=_preview(text, 360),
        executionMode=execution_mode,
        selectedProvider="deterministic-local",
        selectedModel="local-fallback-rules",
        fallbackUsed=True,
        fallbackReason=fallback_reason,
        routeReason=route_reason,
        settingInfluence=setting_influence,
        startedAt=started_at,
        completedAt=completed_at,
        durationMs=duration_ms,
        timeoutSeconds=timeout_seconds,
        modelRole=model_role,
        costDecision=cost_decision,
        estimatedCostUsd=estimated_cost_usd,
        status="fallback_completed",
        missionPlanId=payload.missionPlanId,
        missionStepId=payload.missionStepId,
        error=provider_error,
        createdAt=started_at,
    )
    return store.save_agent_execution(result)


def _save_failed_result(
    store: SQLiteStore,
    payload: AgentExecutionRequest,
    started_at: str,
    started_clock: float,
    input_payload: dict,
    input_preview: str,
    route,
    provider_error: str,
    status: str,
    timeout_seconds: int,
) -> AgentExecutionResult:
    completed_at = now_iso()
    result = AgentExecutionResult(
        id=new_id(),
        agentName=payload.agentName,
        division=payload.division,
        taskType=payload.taskType,
        input=input_payload,
        inputPreview=input_preview,
        output={"text": "", "preview": "", "context": payload.context, "executionMode": "failed"},
        outputPreview="",
        executionMode="failed",
        selectedProvider=route.selectedProvider,
        selectedModel=route.selectedModel,
        fallbackUsed=False,
        routeReason=route.reason,
        settingInfluence=route.settingInfluence,
        startedAt=started_at,
        completedAt=completed_at,
        durationMs=int((time.perf_counter() - started_clock) * 1000),
        timeoutSeconds=timeout_seconds,
        modelRole=route.modelRole,
        costDecision=route.costDecision,
        estimatedCostUsd=route.estimatedCostUsd,
        status=status,
        missionPlanId=payload.missionPlanId,
        missionStepId=payload.missionStepId,
        error=provider_error,
        createdAt=started_at,
    )
    return store.save_agent_execution(result)


def _output_payload(text: str, context: dict, execution_mode: str) -> dict:
    preview = _preview(text, 280)
    return {
        "text": text,
        "preview": preview,
        "context": context,
        "executionMode": execution_mode,
    }


def _fallback_allowed(settings, category: str) -> bool:
    if category == "timeout":
        return settings.enableFallbackOnTimeout
    if category == "model_not_found":
        return settings.enableFallbackOnModelMissing
    return settings.enableFallbackOnProviderError


def _truncate(text: str, max_characters: int) -> str:
    if len(text) <= max_characters:
        return text
    return text[: max_characters - 32] + "\n[truncated by execution settings]"


def _live_pilot_cloud_gate(store: SQLiteStore, payload: AgentExecutionRequest, model: str) -> CostDecision | None:
    live_settings = store.get_live_operations_settings()
    if live_settings is None or live_settings.mode != "live_pilot":
        return None
    is_alfonzo = "alfonzo" in payload.agentName.lower() or "boss agent" in payload.agentName.lower()
    is_allowlisted = payload.agentName in live_settings.cloudSubAgentAllowlist
    if not is_alfonzo and not (live_settings.enableCloudForSubAgents and is_allowlisted):
        return _save_live_pilot_cost_decision(
            store,
            payload,
            model,
            "approval_required",
            "Live Pilot blocked sub-agent OpenAI fanout to preserve budget; deterministic/local execution was used.",
            None,
        )
    usage = [entry for entry in store.list_usage_ledger() if entry.provider == "openai-cloud"]
    run_entries = [entry for entry in usage if payload.missionPlanId and entry.missionPlanId == payload.missionPlanId]
    cycle_id = str(payload.context.get("runCycleId", "")) if payload.context else ""
    cycle_entries = [entry for entry in usage if cycle_id and entry.runCycleId == cycle_id]
    if payload.missionPlanId and len(run_entries) >= live_settings.maxCloudCallsPerRun:
        return _save_live_pilot_cost_decision(
            store,
            payload,
            model,
            "blocked_budget_exceeded",
            f"Live Pilot maxCloudCallsPerRun={live_settings.maxCloudCallsPerRun} reached; cloud call blocked.",
            None,
        )
    if cycle_id and len(cycle_entries) >= live_settings.maxCloudCallsPerCycle:
        return _save_live_pilot_cost_decision(
            store,
            payload,
            model,
            "blocked_budget_exceeded",
            f"Live Pilot maxCloudCallsPerCycle={live_settings.maxCloudCallsPerCycle} reached; cloud call blocked.",
            None,
        )
    return None


def _save_live_pilot_cost_decision(
    store: SQLiteStore,
    payload: AgentExecutionRequest,
    model: str,
    decision: str,
    reason: str,
    estimated_cost: float | None,
) -> CostDecision:
    return store.save_cost_decision(
        CostDecision(
            id=new_id(),
            requestedProvider="openai-cloud",
            requestedModel=model,
            agentName=payload.agentName,
            taskType=payload.taskType,
            estimatedCostUsd=estimated_cost,
            budgetRemainingDaily=None,
            budgetRemainingMonthly=None,
            decision=decision,
            reason=reason,
            createdAt=now_iso(),
        )
    )


def _compact_prompt(prompt: str, payload: AgentExecutionRequest, store: SQLiteStore) -> str:
    live_settings = store.get_live_operations_settings()
    if live_settings is None or not live_settings.enablePromptCompression:
        return prompt
    if live_settings.mode != "live_pilot" and not live_settings.preferCompactPrompts:
        return prompt
    max_chars = 1800 if live_settings.mode == "live_pilot" else 3000
    compact = _truncate(prompt.strip(), max_chars)
    return (
        "Return concise structured output. Do not include long explanations. "
        f"Agent={payload.agentName}; task={payload.taskType}; risk={payload.riskLevel}.\n"
        f"{compact}"
    )


def _openai_output_budget(default_max: int, store: SQLiteStore) -> int:
    live_settings = store.get_live_operations_settings()
    if live_settings and live_settings.mode == "live_pilot":
        return min(default_max, 900)
    return default_max


def _preview(text: str, max_characters: int) -> str:
    return text[:max_characters] + ("..." if len(text) > max_characters else "")


def _cost_sensitivity_for_division(division: str) -> str:
    if division in {"Local Business", "Market Intelligence", "Memory / Learning"}:
        return "high"
    if division == "Command":
        return "low"
    return "medium"


def _system_prompt(agent_name: str, task_type: str) -> str:
    role_prompts = {
        "Alfonzo - Boss Agent": "You are Alfonzo. Be direct, skeptical, strategic, concise, and honest about limitations.",
        "Market Trends Agent": "Identify practical trends and opportunity categories. Keep it brief.",
        "Florida Local Business Scout": "Organize lead categories, cities, and search logic. Do not invent live research.",
        "Website Audit Agent": "Interpret website evidence into practical findings and service opportunities.",
        "No-Website Opportunity Agent": "Evaluate starter website opportunities conservatively.",
        "Offer Strategy Agent": "Turn weaknesses into practical service offers.",
        "Outreach Draft Agent": "Draft outreach only. No sending. Keep it specific and respectful.",
        "Critic / Risk Agent": "Challenge weak evidence and flag risk or approval constraints.",
        "Memory Learning Agent": "Summarize practical lessons only.",
    }
    base_prompt = role_prompts.get(agent_name, "Execute the assigned task conservatively and summarize clearly.")
    return f"{base_prompt} Task: {task_type}. Prefer one short paragraph or 3 bullets max."


def _deterministic_output(agent_name: str, task_type: str, prompt: str, context: dict) -> str:
    context_summary = _compact_context(context)
    text = prompt.strip()

    if agent_name == "Alfonzo - Boss Agent":
        return (
            "Fallback mode. Alfonzo kept the work bounded.\n"
            f"Task: {task_type}.\n"
            f"Assessment: {text[:180]}.\n"
            f"Next move: turn this into a supervised local mission, run only safe steps, and stop before any external action.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Market Trends Agent":
        return (
            "Fallback mode. Trend signal review stayed local.\n"
            "Opportunities: local SEO, website redesign, and review funnel work remain the strongest recurring categories.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Florida Local Business Scout":
        return (
            "Fallback mode. Scout strategy favors Florida local-service businesses with visible digital weakness.\n"
            "Priority cities stay Jacksonville, Tampa, Orlando, and Tallahassee.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Website Audit Agent":
        return (
            "Fallback mode. Website findings were interpreted through local rules only.\n"
            "Focus on weak CTA clarity, contact friction, trust gaps, missing booking paths, and outdated presentation.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "No-Website Opportunity Agent":
        return (
            "Fallback mode. Missing or uncertain websites were treated as starter-site opportunities.\n"
            "Recommend a low-friction starter website or landing page package when confidence is not weak.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Offer Strategy Agent":
        return (
            "Fallback mode. Offer strategy stayed practical: website refresh, starter site, local SEO, review funnel, or lead capture work.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Outreach Draft Agent":
        return (
            "Fallback mode. Draft-only outreach prepared. No messages were sent or queued.\n"
            "Angle: reference one concrete weakness, propose one practical fix, and keep approval required before contact.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Critic / Risk Agent":
        return (
            "Fallback mode. Risk review found no authority to contact, publish, spend, or send.\n"
            "Weak-evidence leads should be deprioritized until audits and confidence improve.\n"
            f"Context: {context_summary}"
        )
    if agent_name == "Memory Learning Agent":
        return (
            "Fallback mode. Lessons were summarized from current local records only.\n"
            "Repeated city/category patterns should influence scoring, but guardrails still control all external action.\n"
            f"Context: {context_summary}"
        )
    return (
        f"Fallback mode. {agent_name} completed '{task_type}' with deterministic local rules only.\n"
        f"Context: {context_summary}"
    )


def _compact_context(context: dict) -> str:
    if not context:
        return "No additional context."
    serialized = json.dumps(context, default=str)
    if len(serialized) > 360:
        return serialized[:357] + "..."
    return serialized
