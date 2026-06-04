from __future__ import annotations

from .agent_executor import execute_agent
from .cost_governance import cost_summary, ensure_cost_settings, estimate_cost
from .execution_intelligence import get_alfonzo_status
from .models import (
    CostGovernanceSettingsPatch,
    AgentExecutionRequest,
    LiveAlfonzoTestResult,
    LiveOperationsSettings,
    LiveOperationsSettingsPatch,
    LiveOperationsStatus,
    LiveRunCostPreview,
    LiveRunCostPreviewRequest,
    ModelRoleConfigPatch,
    OpenAIProviderSettingsPatch,
    OperationsActivitySummary,
    RealDataSettingsPatch,
    SourceReadinessItem,
)
from .openai_provider import ensure_openai_settings, openai_status, update_openai_settings
from .real_data import ensure_real_data_settings, update_real_data_settings
from .runtime import refresh_model_provider_statuses
from .storage import SQLiteStore
from .utils import now_iso


def ensure_live_operations_settings(store: SQLiteStore) -> LiveOperationsSettings:
    settings = store.get_live_operations_settings()
    if settings is not None:
        return settings
    return store.save_live_operations_settings(LiveOperationsSettings(updatedAt=now_iso()))


def update_live_operations_settings(store: SQLiteStore, patch: LiveOperationsSettingsPatch) -> LiveOperationsSettings:
    return store.update_live_operations_settings(patch)


def enable_guided_live(store: SQLiteStore) -> LiveOperationsStatus:
    store.update_live_operations_settings(
        {
            "mode": "guided_live",
            "allowEmergencyFallback": True,
            "allowPlaceholderData": True,
            "requireApprovalForExternalActions": True,
            "requireApprovalForPaidActions": True,
            "requireApprovalForDestructiveActions": True,
        }
    )
    update_openai_settings(
        store,
        OpenAIProviderSettingsPatch(
            enabled=True,
            allowCloudForAlfonzo=True,
            allowCloudForCritic=True,
            allowCloudForSubAgents=False,
            defaultModel="gpt-5.1-mini",
            alfonzoModel="gpt-5.1-mini",
            criticModel="gpt-5.1-mini",
        ),
    )
    store.update_model_role_config(
        "alfonzo_executive",
        ModelRoleConfigPatch(
            primaryProvider="openai-cloud",
            primaryModel="gpt-5.1-mini",
            secondaryProvider="ollama-local",
            secondaryModel="llama3.1:8b",
            fallbackProvider="deterministic-local",
            fallbackModel="local-orchestrator-rules",
            notes="Guided live default: OpenAI primary at the cheaper configured role, Ollama secondary, deterministic emergency fallback.",
        ),
    )
    store.update_model_role_config(
        "critic_risk",
        ModelRoleConfigPatch(primaryProvider="openai-cloud", primaryModel="gpt-5.1-mini", notes="Guided live default: cheaper OpenAI risk review model."),
    )
    store.update_cost_settings(
        CostGovernanceSettingsPatch(
            enabled=True,
            monthlyBudgetUsd=20.0,
            dailyBudgetUsd=2.0,
            perRunBudgetUsd=0.25,
            warnAtPercent=50,
            pauseAtPercent=90,
            hardStopWhenExceeded=True,
            allowOverrideWithApproval=True,
        )
    )
    update_real_data_settings(store, RealDataSettingsPatch(mode="real_preferred", requireSourceLabels=True))
    refresh_model_provider_statuses(store)
    return live_operations_status(store)


def enable_live_pilot(store: SQLiteStore) -> LiveOperationsStatus:
    store.update_live_operations_settings(
        {
            "mode": "live_pilot",
            "allowEmergencyFallback": True,
            "allowPlaceholderData": True,
            "requireApprovalForExternalActions": True,
            "requireApprovalForPaidActions": True,
            "requireApprovalForDestructiveActions": True,
            "maxCloudCallsPerRun": 3,
            "maxCloudCallsPerCycle": 5,
            "requireCostPreviewBeforeRun": True,
            "preferCompactPrompts": True,
            "enablePromptCompression": True,
            "enableCloudForSubAgents": False,
            "cloudSubAgentAllowlist": ["Critic / Risk Agent"],
        }
    )
    update_openai_settings(
        store,
        OpenAIProviderSettingsPatch(
            enabled=True,
            allowCloudForAlfonzo=True,
            allowCloudForCritic=True,
            allowCloudForSubAgents=False,
            defaultModel="gpt-5.1-mini",
            alfonzoModel="gpt-5.1-mini",
            criticModel="gpt-5.1-mini",
        ),
    )
    for config_id, patch in {
        "alfonzo_executive": ModelRoleConfigPatch(
            primaryProvider="openai-cloud",
            primaryModel="gpt-5.1-mini",
            secondaryProvider="ollama-local",
            secondaryModel="llama3.1:8b",
            fallbackProvider="deterministic-local",
            fallbackModel="local-orchestrator-rules",
            maxInputCharacters=2500,
            maxOutputCharacters=900,
            temperature=0.2,
            notes="Live Pilot: efficient OpenAI model for Alfonzo only, compact prompts, short structured output.",
        ),
        "critic_risk": ModelRoleConfigPatch(
            primaryProvider="openai-cloud",
            primaryModel="gpt-5.1-mini",
            secondaryProvider="ollama-local",
            secondaryModel="llama3.1:8b",
            fallbackProvider="deterministic-local",
            fallbackModel="risk-rules",
            maxInputCharacters=1800,
            maxOutputCharacters=700,
            temperature=0.1,
            notes="Live Pilot: Critic can use OpenAI only when the executor cloud-call budget permits it.",
        ),
        "research": ModelRoleConfigPatch(primaryProvider="deterministic-local", primaryModel="research-rules", secondaryProvider="ollama-local", secondaryModel="llama3.1:8b", fallbackProvider="deterministic-local", fallbackModel="research-rules", notes="Live Pilot: no broad research cloud fanout."),
        "drafting": ModelRoleConfigPatch(primaryProvider="deterministic-local", primaryModel="draft-rules", secondaryProvider="ollama-local", secondaryModel="llama3.1:8b", fallbackProvider="deterministic-local", fallbackModel="draft-rules", notes="Live Pilot: drafting stays local/deterministic unless explicitly changed."),
        "summarization": ModelRoleConfigPatch(primaryProvider="deterministic-local", primaryModel="summary-rules", secondaryProvider="ollama-local", secondaryModel="llama3.1:8b", fallbackProvider="deterministic-local", fallbackModel="summary-rules", notes="Live Pilot: summaries stay cheap/local by default."),
        "ecommerce_ideation": ModelRoleConfigPatch(primaryProvider="deterministic-local", primaryModel="commerce-ideation-rules", secondaryProvider="ollama-local", secondaryModel="llama3.1:8b", fallbackProvider="deterministic-local", fallbackModel="commerce-ideation-rules", notes="Live Pilot: e-commerce ideation avoids OpenAI fanout by default."),
        "mail_drafting": ModelRoleConfigPatch(primaryProvider="deterministic-local", primaryModel="email-draft-rules", secondaryProvider="ollama-local", secondaryModel="llama3.1:8b", fallbackProvider="deterministic-local", fallbackModel="email-draft-rules", notes="Live Pilot: mail drafting stays local until Gmail/live mail is configured."),
    }.items():
        store.update_model_role_config(config_id, patch)
    store.update_cost_settings(
        CostGovernanceSettingsPatch(
            enabled=True,
            monthlyBudgetUsd=20.0,
            dailyBudgetUsd=1.0,
            perRunBudgetUsd=0.05,
            perCycleBudgetUsd=0.15,
            warnAtPercent=50,
            pauseAtPercent=90,
            hardStopWhenExceeded=True,
            allowOverrideWithApproval=True,
        )
    )
    update_real_data_settings(store, RealDataSettingsPatch(mode="real_preferred", requireSourceLabels=True))
    refresh_model_provider_statuses(store)
    return live_operations_status(store)


def pause_live_operations(store: SQLiteStore) -> LiveOperationsSettings:
    return store.update_live_operations_settings({"mode": "paused"})


def preview_run_cost(store: SQLiteStore, request: LiveRunCostPreviewRequest) -> LiveRunCostPreview:
    settings = ensure_live_operations_settings(store)
    openai = openai_status(store)
    cost = cost_summary(store)
    mode = request.mode or settings.mode
    selected = request.selectedRoutines or ["System Health Review", "Tool Access Review", "Learning Insight Review"]
    goal_text = request.command or request.goal or ""
    wants_critic = any(word in goal_text.lower() for word in ["risk", "approval", "send", "publish", "spend", "trade", "delete"])
    cloud_calls = 1 if mode in {"live_pilot", "guided_live", "live_safe"} else 0
    if mode == "live_pilot" and wants_critic and "Critic / Risk Agent" in settings.cloudSubAgentAllowlist:
        cloud_calls += 1
    elif mode in {"guided_live", "live_safe"} and wants_critic:
        cloud_calls += 1
    local_calls = max(1, len(selected) * 2)
    if mode == "live_pilot":
        cloud_calls = min(cloud_calls, settings.maxCloudCallsPerRun)
    input_chars = 900 + min(len(goal_text), 1000) + (250 * len(selected))
    output_chars = 700 if mode == "live_pilot" else 1200
    input_tokens, output_tokens, _total, estimated, pricing_reason = estimate_cost(
        store,
        "openai-cloud",
        ensure_openai_settings(store).alfonzoModel,
        input_chars * max(1, cloud_calls),
        output_chars * max(1, cloud_calls),
    )
    blockers: list[str] = []
    warnings: list[str] = []
    if not openai.apiKeyPresent:
        blockers.append("OpenAI key is missing; Live Pilot will not make cloud calls.")
    if not openai.enabled:
        blockers.append("OpenAI provider is disabled.")
    if cloud_calls > settings.maxCloudCallsPerRun:
        blockers.append(f"Projected cloud calls exceed maxCloudCallsPerRun={settings.maxCloudCallsPerRun}.")
    if estimated is None:
        warnings.append(pricing_reason)
    elif estimated > ensure_cost_settings(store).perRunBudgetUsd:
        blockers.append(f"Projected cost ${estimated:.6f} exceeds per-run budget ${ensure_cost_settings(store).perRunBudgetUsd:.2f}.")
    if cost.dailyRemainingUsd <= 0 or cost.monthlyRemainingUsd <= 0:
        blockers.append("App-level daily or monthly model budget is exhausted.")
    if mode == "live_pilot" and not settings.requireCostPreviewBeforeRun:
        warnings.append("Cost preview is optional, but Live Pilot is safer with preview required.")
    recommendation = "Run Low-Cost Live Pilot." if not blockers else "Fix blockers or run fallback_only/offline smoke tests."
    if mode == "live_pilot":
        recommendation += " Sub-agents stay local/deterministic unless explicitly allowlisted."
    return LiveRunCostPreview(
        projectedCloudCalls=cloud_calls,
        projectedLocalFallbackCalls=local_calls,
        estimatedInputTokens=input_tokens,
        estimatedOutputTokens=output_tokens,
        estimatedCostMinUsd=estimated,
        estimatedCostMaxUsd=estimated,
        budgetRemainingDaily=cost.dailyRemainingUsd,
        budgetRemainingMonthly=cost.monthlyRemainingUsd,
        willRun=not blockers,
        blockers=blockers,
        warnings=warnings,
        recommendation=recommendation,
        modelsExpected=[ensure_openai_settings(store).alfonzoModel] if cloud_calls else [],
    )


def test_alfonzo_live(store: SQLiteStore) -> LiveAlfonzoTestResult:
    openai = openai_status(store)
    if not openai.apiKeyPresent:
        return LiveAlfonzoTestResult(
            status="blocked_missing_key",
            message="OpenAI key is not configured. No cloud call was made.",
            providerStatus=openai,
            recommendedAction="Set OPENAI_API_KEY or store the key in macOS Keychain, then retry the tiny live test.",
        )
    if not openai.enabled:
        return LiveAlfonzoTestResult(
            status="blocked_provider_disabled",
            message="OpenAI provider is disabled. No cloud call was made.",
            providerStatus=openai,
            recommendedAction="Enable OpenAI provider or switch to Live Pilot setup.",
        )
    preview = preview_run_cost(store, LiveRunCostPreviewRequest(selectedRoutines=["Alfonzo Tiny Live Test"], mode="live_pilot"))
    if preview.blockers:
        return LiveAlfonzoTestResult(
            status="blocked_cost_or_setup",
            message="Tiny Alfonzo live test was blocked before any cloud call.",
            providerStatus=openai,
            estimatedCostUsd=preview.estimatedCostMaxUsd,
            recommendedAction="; ".join(preview.blockers),
        )
    execution = execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Alfonzo - Boss Agent",
            division="Command",
            taskType="mission_planning",
            prompt="Live pilot test. In one concise JSON-like object, state whether you are online and give one next action. Do not call tools.",
            riskLevel="low",
            requiredCapabilities=["executive_reasoning"],
            context={"livePilotTest": True, "maxCloudCalls": 1},
        ),
    )
    return LiveAlfonzoTestResult(
        status=execution.status,
        message="Tiny Alfonzo live test completed." if execution.executionMode == "openai_live" else "Alfonzo test completed without OpenAI live execution.",
        execution=execution.model_dump(),
        providerStatus=openai_status(store),
        estimatedCostUsd=execution.estimatedCostUsd,
        recommendedAction="Use Run Low-Cost Live Pilot for one bounded operating cycle." if execution.executionMode == "openai_live" else "Check route reason and provider/cost settings.",
    )


def live_operations_status(store: SQLiteStore) -> LiveOperationsStatus:
    settings = ensure_live_operations_settings(store)
    openai = openai_status(store)
    alfonzo = get_alfonzo_status(store)
    cost = cost_summary(store)
    real_data = ensure_real_data_settings(store)
    tools = store.list_tool_definitions()
    pending = [gate for gate in store.list_approval_gates() if gate.status == "pending"]
    connected_tools = [tool for tool in tools if tool.status in {"available", "connected", "enabled"}]
    blocked_tools = [tool for tool in tools if tool.status in {"disabled", "not_configured", "disconnected", "error", "unavailable"}]
    blockers: list[str] = []
    warnings: list[str] = []
    actions: list[str] = []
    if not openai.apiKeyPresent:
        blockers.append("OpenAI key is missing. Set OPENAI_API_KEY or store a key in macOS Keychain.")
        actions.append("Add an OpenAI key, then test the provider.")
    if not openai.enabled:
        blockers.append("OpenAI provider is disabled.")
        actions.append("Enable OpenAI provider for Alfonzo.")
    if settings.requireOpenAIForAlfonzo and alfonzo.selectedProvider != "openai-cloud":
        blockers.append("Live Operations requires OpenAI for Alfonzo, but Alfonzo is not routed to OpenAI.")
    if real_data.mode == "no_placeholder" and not _has_real_sources(store):
        blockers.append("Real Data Mode blocks placeholders but no real source connector is configured.")
    if real_data.mode != "no_placeholder" and settings.allowPlaceholderData:
        warnings.append("Placeholder/sample data is allowed. Outputs must stay labeled and lower-confidence.")
    if alfonzo.fallbackActive:
        warnings.append(f"Alfonzo is using fallback: {alfonzo.fallbackReason or 'provider unavailable or mode forced fallback.'}")
    if settings.mode == "live_pilot":
        warnings.append("Live Pilot is active: cloud calls are capped and most sub-agents stay local/deterministic to preserve budget.")
    if cost.warnings:
        warnings.extend(cost.warnings)
    if not actions:
        actions.append("Run safe operations and monitor approvals/logs.")
    ready = not blockers and openai.apiKeyPresent and openai.enabled and cost.dailyRemainingUsd > 0
    if alfonzo.selectedProvider == "openai-cloud" and not alfonzo.fallbackActive:
        alfonzo_live_status = "openai_live"
    elif alfonzo.selectedProvider == "ollama-local" and not alfonzo.fallbackActive:
        alfonzo_live_status = "ollama_local"
    elif alfonzo.fallbackActive:
        alfonzo_live_status = "deterministic_emergency_fallback" if settings.mode in {"guided_live", "live_safe", "live_pilot"} else "deterministic_fallback"
    else:
        alfonzo_live_status = alfonzo.currentExecutionMode
    return LiveOperationsStatus(
        alfonzoLiveStatus=alfonzo_live_status,
        selectedAlfonzoProvider=alfonzo.selectedProvider,
        selectedAlfonzoModel=alfonzo.selectedModel,
        openaiConfigured=openai.apiKeyPresent,
        openaiEnabled=openai.enabled,
        costGovernanceReady=ensure_cost_settings(store).enabled and cost.dailyBudgetUsd > 0 and cost.monthlyBudgetUsd > 0,
        budgetRemaining=cost.dailyRemainingUsd,
        realDataMode=real_data.mode,
        placeholderAllowed=settings.allowPlaceholderData and real_data.mode != "no_placeholder",
        pendingApprovalCount=len(pending),
        connectedToolCount=len(connected_tools),
        blockedToolCount=len(blocked_tools),
        readyForLiveSafeRun=ready,
        blockers=blockers,
        warnings=warnings,
        recommendedNextActions=actions,
    )


def source_readiness(store: SQLiteStore) -> list[SourceReadinessItem]:
    real_data = ensure_real_data_settings(store)
    tools = store.list_tool_definitions()
    connected_by_division = {
        division: [tool.name for tool in tools if division in tool.allowedDivisions and tool.status in {"available", "connected", "enabled"}]
        for division in ["Local Business", "Mail / Admin", "E-Commerce", "Content Creation", "Builder / Coding", "Market Intelligence", "Command"]
    }
    missing_by_division = {
        division: [tool.name for tool in tools if division in tool.allowedDivisions and tool.status in {"not_configured", "disabled", "disconnected", "error", "unavailable"}]
        for division in connected_by_division
    }
    return [
        _readiness_item(store, "Local Business", connected_by_division, missing_by_division, real_data.allowPlaceholderLeads, "Google Business/search provider", _lead_counts(store)),
        _readiness_item(store, "Mail / Admin", connected_by_division, missing_by_division, real_data.allowSampleMail, "Gmail OAuth read/draft connector", _mail_counts(store)),
        _readiness_item(store, "E-Commerce", connected_by_division, missing_by_division, real_data.allowPlaceholderEcommerceIdeas, "Etsy/Printify/Shopify draft connectors", _ecommerce_counts(store)),
        _readiness_item(store, "Content Creation", connected_by_division, missing_by_division, False, "Content platform draft connectors", (0, 0)),
        _readiness_item(store, "Builder / Coding", connected_by_division, missing_by_division, False, "Codex CLI controlled execution", (0, len(store.list_agent_executions()))),
        _readiness_item(store, "Market Intelligence", connected_by_division, missing_by_division, real_data.allowSampleData, "More live RSS/news/search sources", _market_counts(store)),
        _readiness_item(store, "Agent Communications", {"Agent Communications": connected_by_division.get("Command", [])}, {"Agent Communications": missing_by_division.get("Command", [])}, False, "Slack bot token and channel mappings", (0, len(store.list_slack_message_records()))),
    ]


def operations_activity_summary(store: SQLiteStore) -> OperationsActivitySummary:
    usage = cost_summary(store)
    executions = store.list_agent_executions()[:50]
    tool_executions = store.list_tool_executions()[:50]
    pending = [gate for gate in store.list_approval_gates() if gate.status == "pending"]
    cycles = store.list_autonomous_cycles()
    placeholder_records = _count_placeholder_records(store)
    real_records = _count_real_records(store)
    failed = [execution for execution in executions if execution.status in {"failed", "timed_out"}]
    highlights = [
        f"{len(cycles)} autonomous cycle(s) recorded.",
        f"{len(executions)} recent agent execution(s) available.",
        f"{len(pending)} approval gate(s) pending.",
    ]
    warnings = []
    if placeholder_records:
        warnings.append(f"{placeholder_records} record(s) are sample/placeholder/model-generated and should be treated as lower confidence.")
    if failed:
        warnings.append(f"{len(failed)} recent execution(s) failed or timed out.")
    return OperationsActivitySummary(
        generatedAt=now_iso(),
        completedCycles=len([cycle for cycle in cycles if cycle.status == "completed"]),
        recentAgentExecutions=len(executions),
        recentToolExecutions=len(tool_executions),
        pendingApprovals=len(pending),
        failedExecutions=len(failed),
        estimatedCostToday=usage.dailyEstimatedUsd,
        placeholderRecords=placeholder_records,
        realRecords=real_records,
        highlights=highlights,
        warnings=warnings,
    )


def _readiness_item(store: SQLiteStore, division: str, connected: dict, missing: dict, placeholder_allowed: bool, connector: str, counts: tuple[int, int]) -> SourceReadinessItem:
    placeholder_count, real_count = counts
    score = min(100, (35 if connected.get(division) else 0) + (35 if real_count else 0) + (20 if not placeholder_allowed else 5) + 10)
    blockers = [] if connected.get(division) else [f"Missing live connector: {connector}"]
    return SourceReadinessItem(
        division=division,
        liveReadinessScore=score,
        realDataStatus="real_ready" if real_count else "draft_or_placeholder_only",
        connectedTools=connected.get(division, []),
        missingTools=missing.get(division, []),
        placeholderAllowed=placeholder_allowed,
        placeholderRecordsCount=placeholder_count,
        realRecordsCount=real_count,
        nextConnectorNeeded=connector,
        currentBlockers=blockers,
        approvalRules=["External-facing, paid, destructive, publishing, and sending actions require approval."],
    )


def _lead_counts(store: SQLiteStore) -> tuple[int, int]:
    leads = store.list_leads()
    placeholder = len([lead for lead in leads if lead.sourceType in {"placeholder", "model_generated"} or lead.source in {"placeholder", "sample"}])
    real = len([lead for lead in leads if lead.sourceType in {"manual", "imported", "live_researched"}])
    return placeholder, real


def _mail_counts(store: SQLiteStore) -> tuple[int, int]:
    messages = store.list_mail_message_summaries()
    sample = len([message for message in messages if "sample" in message.labels])
    return sample, max(0, len(messages) - sample)


def _ecommerce_counts(store: SQLiteStore) -> tuple[int, int]:
    ideas = store.list_ecommerce_ideas()
    placeholder = len([idea for idea in ideas if idea.sourceType in {"placeholder", "model_generated"}])
    real = len([idea for idea in ideas if idea.sourceType in {"manual", "imported", "researched"}])
    return placeholder, real


def _market_counts(store: SQLiteStore) -> tuple[int, int]:
    trends = store.list_trends()
    placeholder = len([trend for trend in trends if trend.sourceName.lower() in {"sample", "placeholder"} or "sample" in trend.sourceName.lower()])
    return placeholder, max(0, len(trends) - placeholder)


def _count_placeholder_records(store: SQLiteStore) -> int:
    return _lead_counts(store)[0] + _mail_counts(store)[0] + _ecommerce_counts(store)[0] + _market_counts(store)[0]


def _count_real_records(store: SQLiteStore) -> int:
    return _lead_counts(store)[1] + _mail_counts(store)[1] + _ecommerce_counts(store)[1] + _market_counts(store)[1]


def _has_real_sources(store: SQLiteStore) -> bool:
    return _count_real_records(store) > 0
