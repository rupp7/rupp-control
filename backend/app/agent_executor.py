from __future__ import annotations

import json

from .models import AgentExecutionRequest, AgentExecutionResult, ModelRouteRequest
from .ollama_client import DEFAULT_GENERATION_TIMEOUT_SECONDS, OllamaClient
from .runtime import route_model
from .storage import SQLiteStore
from .utils import new_id, now_iso


def execute_agent(store: SQLiteStore, payload: AgentExecutionRequest) -> AgentExecutionResult:
    started_at = now_iso()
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
    input_payload = {
        "prompt": payload.prompt,
        "context": payload.context,
        "riskLevel": payload.riskLevel,
        "requiredCapabilities": payload.requiredCapabilities,
    }

    if route.selectedProvider == "ollama-local":
        try:
            response = OllamaClient().generate(
                prompt=payload.prompt,
                model=route.selectedModel,
                system_prompt=_system_prompt(payload.agentName, payload.taskType),
                timeout_seconds=DEFAULT_GENERATION_TIMEOUT_SECONDS,
            )
            result = AgentExecutionResult(
                id=new_id(),
                agentName=payload.agentName,
                division=payload.division,
                taskType=payload.taskType,
                input=input_payload,
                output=_output_payload(response.output, payload.context, "real_model"),
                executionMode="real_model",
                selectedProvider="ollama-local",
                selectedModel=response.model,
                fallbackUsed=route.fallbackUsed,
                routeReason=route.reason,
                startedAt=started_at,
                completedAt=now_iso(),
                status="completed",
                missionPlanId=payload.missionPlanId,
                missionStepId=payload.missionStepId,
            )
            return store.save_agent_execution(result)
        except RuntimeError as error:
            return _save_fallback_result(
                store,
                payload,
                started_at,
                route.reason + f" Ollama execution failed: {error}. Falling back to deterministic local execution.",
                str(error),
            )

    if route.selectedProvider == "deterministic-local":
        text = _deterministic_output(payload.agentName, payload.taskType, payload.prompt, payload.context)
        result = AgentExecutionResult(
            id=new_id(),
            agentName=payload.agentName,
            division=payload.division,
            taskType=payload.taskType,
            input=input_payload,
            output=_output_payload(text, payload.context, "deterministic_fallback"),
            executionMode="deterministic_fallback",
            selectedProvider="deterministic-local",
            selectedModel=route.selectedModel,
            fallbackUsed=True,
            routeReason=route.reason,
            startedAt=started_at,
            completedAt=now_iso(),
            status="completed",
            missionPlanId=payload.missionPlanId,
            missionStepId=payload.missionStepId,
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
        output=_output_payload(placeholder_text, payload.context, "placeholder"),
        executionMode="placeholder",
        selectedProvider=route.selectedProvider,
        selectedModel=route.selectedModel,
        fallbackUsed=route.fallbackUsed,
        routeReason=route.reason,
        startedAt=started_at,
        completedAt=now_iso(),
        status="completed",
        missionPlanId=payload.missionPlanId,
        missionStepId=payload.missionStepId,
    )
    return store.save_agent_execution(result)


def _save_fallback_result(
    store: SQLiteStore,
    payload: AgentExecutionRequest,
    started_at: str,
    route_reason: str,
    provider_error: str,
) -> AgentExecutionResult:
    text = _deterministic_output(payload.agentName, payload.taskType, payload.prompt, payload.context)
    result = AgentExecutionResult(
        id=new_id(),
        agentName=payload.agentName,
        division=payload.division,
        taskType=payload.taskType,
        input={
            "prompt": payload.prompt,
            "context": payload.context,
            "riskLevel": payload.riskLevel,
            "requiredCapabilities": payload.requiredCapabilities,
        },
        output=_output_payload(text, payload.context, "deterministic_fallback"),
        executionMode="deterministic_fallback",
        selectedProvider="deterministic-local",
        selectedModel="local-fallback-rules",
        fallbackUsed=True,
        routeReason=route_reason,
        startedAt=started_at,
        completedAt=now_iso(),
        status="completed",
        missionPlanId=payload.missionPlanId,
        missionStepId=payload.missionStepId,
        error=provider_error,
    )
    return store.save_agent_execution(result)


def _output_payload(text: str, context: dict, execution_mode: str) -> dict:
    preview = text[:280] + ("..." if len(text) > 280 else "")
    return {
        "text": text,
        "preview": preview,
        "context": context,
        "executionMode": execution_mode,
    }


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
