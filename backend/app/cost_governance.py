from __future__ import annotations

from datetime import datetime, timezone

from .models import (
    CostCheckRequest,
    CostDecision,
    CostGovernanceSettings,
    CostGovernanceSettingsPatch,
    CostSummary,
    ModelPricingConfig,
    UsageLedgerEntry,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso


def ensure_cost_defaults(store: SQLiteStore) -> None:
    ensure_cost_settings(store)
    existing = {(item.provider, item.model) for item in store.list_model_pricing_configs()}
    now = now_iso()
    defaults = [
        ModelPricingConfig(id="openai-gpt-5.1", provider="openai-cloud", model="gpt-5.1", inputPricePerMillionTokens=5.0, outputPricePerMillionTokens=15.0, notes="Local safety estimate for app-level budgeting. Verify exact pricing in OpenAI billing before trusting estimates.", updatedAt=now),
        ModelPricingConfig(id="openai-gpt-5.1-mini", provider="openai-cloud", model="gpt-5.1-mini", inputPricePerMillionTokens=0.4, outputPricePerMillionTokens=1.6, notes="Local safety estimate for Live Pilot budgeting. Verify exact pricing in OpenAI billing before trusting estimates.", updatedAt=now),
        ModelPricingConfig(id="openai-gpt-5.1-nano", provider="openai-cloud", model="gpt-5.1-nano", inputPricePerMillionTokens=0.1, outputPricePerMillionTokens=0.4, notes="Local safety estimate for cheapest classification/summarization. Verify exact pricing in OpenAI billing before trusting estimates.", updatedAt=now),
        ModelPricingConfig(id="ollama-local", provider="ollama-local", model="local", inputPricePerMillionTokens=0, outputPricePerMillionTokens=0, notes="Local model execution has no API usage cost, but may use local compute.", updatedAt=now),
        ModelPricingConfig(id="deterministic-local", provider="deterministic-local", model="local-fallback-rules", inputPricePerMillionTokens=0, outputPricePerMillionTokens=0, notes="Deterministic fallback has no API usage cost.", updatedAt=now),
    ]
    for config in defaults:
        if (config.provider, config.model) not in existing:
            store.save_model_pricing_config(config)
        elif config.provider == "openai-cloud":
            current = next((item for item in store.list_model_pricing_configs() if item.provider == config.provider and item.model == config.model), None)
            if current and (current.inputPricePerMillionTokens is None or current.outputPricePerMillionTokens is None):
                store.save_model_pricing_config(current.model_copy(update={
                    "inputPricePerMillionTokens": config.inputPricePerMillionTokens,
                    "outputPricePerMillionTokens": config.outputPricePerMillionTokens,
                    "notes": config.notes,
                    "updatedAt": now,
                }))


def ensure_cost_settings(store: SQLiteStore) -> CostGovernanceSettings:
    current = store.get_cost_settings()
    if current is not None:
        return current
    return store.save_cost_settings(CostGovernanceSettings(updatedAt=now_iso()))


def update_cost_settings(store: SQLiteStore, patch: CostGovernanceSettingsPatch) -> CostGovernanceSettings:
    return store.update_cost_settings(patch)


def estimate_tokens(characters: int) -> int:
    return max(1, int(characters / 4))


def estimate_cost(store: SQLiteStore, provider: str, model: str, input_characters: int, output_characters: int) -> tuple[int, int, int, float | None, str]:
    input_tokens = estimate_tokens(input_characters)
    output_tokens = estimate_tokens(output_characters)
    total = input_tokens + output_tokens
    configs = store.list_model_pricing_configs()
    config = next((item for item in configs if item.provider == provider and item.model == model), None)
    if config is None:
        config = next((item for item in configs if item.provider == provider and item.model == "local"), None)
    if config is None or config.inputPricePerMillionTokens is None or config.outputPricePerMillionTokens is None:
        return input_tokens, output_tokens, total, None, "Pricing is not configured; cost estimate is unknown."
    cost = ((input_tokens / 1_000_000) * config.inputPricePerMillionTokens) + ((output_tokens / 1_000_000) * config.outputPricePerMillionTokens)
    return input_tokens, output_tokens, total, round(cost, 6), "Estimated from local pricing config."


def check_cost(store: SQLiteStore, request: CostCheckRequest) -> CostDecision:
    ensure_cost_defaults(store)
    settings = ensure_cost_settings(store)
    input_tokens, output_tokens, _total, estimated, pricing_reason = estimate_cost(
        store,
        request.provider,
        request.model,
        request.inputCharacters,
        request.outputCharacters,
    )
    daily, monthly = _usage_totals(store)
    remaining_daily = max(0.0, settings.dailyBudgetUsd - daily)
    remaining_monthly = max(0.0, settings.monthlyBudgetUsd - monthly)
    decision = "allowed"
    reason = pricing_reason
    if not settings.enabled:
        reason = "Cost governance disabled; call allowed but usage is still logged."
    elif request.provider != "openai-cloud":
        reason = "No paid cloud cost expected for this provider."
        estimated = estimated or 0.0
    elif estimated is None:
        decision = "approval_required"
        reason = "OpenAI pricing is not configured; approval required before unknown-cost cloud execution."
    elif estimated > settings.perRunBudgetUsd:
        decision = "blocked_budget_exceeded" if settings.hardStopWhenExceeded else "approval_required"
        reason = f"Estimated cost ${estimated:.6f} exceeds per-run budget ${settings.perRunBudgetUsd:.2f}."
    elif estimated > remaining_daily or estimated > remaining_monthly:
        decision = "blocked_budget_exceeded" if settings.hardStopWhenExceeded else "approval_required"
        reason = "Estimated cost exceeds remaining daily or monthly app-level budget."
    elif _percent(daily + estimated, settings.dailyBudgetUsd) >= settings.pauseAtPercent or _percent(monthly + estimated, settings.monthlyBudgetUsd) >= settings.pauseAtPercent:
        decision = "approval_required"
        reason = f"Usage would cross pause threshold ({settings.pauseAtPercent}%)."
    elif _percent(daily + estimated, settings.dailyBudgetUsd) >= settings.warnAtPercent or _percent(monthly + estimated, settings.monthlyBudgetUsd) >= settings.warnAtPercent:
        decision = "allowed_with_warning"
        reason = f"Usage would cross warning threshold ({settings.warnAtPercent}%)."

    cost_decision = CostDecision(
        id=new_id(),
        requestedProvider=request.provider,
        requestedModel=request.model,
        agentName=request.agentName,
        taskType=request.taskType,
        estimatedCostUsd=estimated,
        budgetRemainingDaily=remaining_daily,
        budgetRemainingMonthly=remaining_monthly,
        decision=decision,
        reason=reason,
        createdAt=now_iso(),
    )
    return store.save_cost_decision(cost_decision)


def record_usage(
    store: SQLiteStore,
    provider: str,
    model: str,
    agent_name: str,
    division: str,
    task_type: str,
    input_characters: int,
    output_characters: int,
    duration_ms: int | None,
    status: str,
    mission_plan_id: str | None = None,
    mission_step_id: str | None = None,
    run_cycle_id: str | None = None,
) -> UsageLedgerEntry:
    input_tokens, output_tokens, total_tokens, estimated, _reason = estimate_cost(store, provider, model, input_characters, output_characters)
    entry = UsageLedgerEntry(
        id=new_id(),
        provider=provider,
        model=model,
        agentName=agent_name,
        division=division,
        taskType=task_type,
        missionPlanId=mission_plan_id,
        missionStepId=mission_step_id,
        runCycleId=run_cycle_id,
        inputTokenEstimate=input_tokens,
        outputTokenEstimate=output_tokens,
        totalTokenEstimate=total_tokens,
        estimatedCostUsd=estimated,
        durationMs=duration_ms,
        status=status,
        createdAt=now_iso(),
    )
    return store.save_usage_ledger_entry(entry)


def cost_summary(store: SQLiteStore) -> CostSummary:
    settings = ensure_cost_settings(store)
    daily, monthly = _usage_totals(store)
    warnings: list[str] = []
    if _percent(daily, settings.dailyBudgetUsd) >= settings.warnAtPercent:
        warnings.append("Daily app-level model budget warning threshold reached.")
    if _percent(monthly, settings.monthlyBudgetUsd) >= settings.warnAtPercent:
        warnings.append("Monthly app-level model budget warning threshold reached.")
    return CostSummary(
        dailyEstimatedUsd=round(daily, 6),
        monthlyEstimatedUsd=round(monthly, 6),
        dailyBudgetUsd=settings.dailyBudgetUsd,
        monthlyBudgetUsd=settings.monthlyBudgetUsd,
        dailyRemainingUsd=round(max(0.0, settings.dailyBudgetUsd - daily), 6),
        monthlyRemainingUsd=round(max(0.0, settings.monthlyBudgetUsd - monthly), 6),
        recentUsageCount=len(store.list_usage_ledger()[:100]),
        recentDecisions=store.list_cost_decisions()[:10],
        warnings=warnings,
    )


def _usage_totals(store: SQLiteStore) -> tuple[float, float]:
    today = datetime.now(timezone.utc).date()
    daily = 0.0
    monthly = 0.0
    for entry in store.list_usage_ledger():
        if entry.estimatedCostUsd is None:
            continue
        try:
            created = datetime.fromisoformat(entry.createdAt.replace("Z", "+00:00"))
        except ValueError:
            continue
        if created.year == today.year and created.month == today.month:
            monthly += entry.estimatedCostUsd
            if created.date() == today:
                daily += entry.estimatedCostUsd
    return daily, monthly


def _percent(value: float, budget: float) -> float:
    if budget <= 0:
        return 100.0
    return (value / budget) * 100
