from __future__ import annotations

from .models import (
    AgentRuntimeProfile,
    AgentRuntimeProfileCreate,
    Division,
    ModelProvider,
    ModelRouteDecision,
    ModelRouteRequest,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso

NEGATIVE_ROUTE_RATINGS = {"bad_route", "too_expensive", "too_weak", "too_slow", "failed"}


def ensure_runtime_defaults(store: SQLiteStore) -> None:
    if not store.list_divisions():
        now = now_iso()
        for item in [
            ("command", "Command", "Executive planning, orchestration, approvals, and final judgment.", ["Alfonzo - Boss Agent", "Critic / Risk Agent"], False),
            ("local-business", "Local Business", "Florida and future local-business lead intelligence workflows.", ["Florida Local Business Scout", "Digital Presence Detective", "Website Audit Agent"], False),
            ("ecommerce", "E-Commerce", "Product research, listing drafts, marketplace operations, and commerce guardrails.", ["E-Commerce Product Research Agent", "Listing Draft Agent"], True),
            ("content", "Content Creation", "Content strategy, drafts, repurposing, and publishing preparation.", ["Content Strategy Agent"], True),
            ("market-intel", "Market Intelligence", "Trends, news, competitive signals, and opportunity research.", ["Market Trends Agent"], False),
            ("builder", "Builder / Coding", "Codex-backed software build, test, and refactor missions.", ["Builder Agent"], True),
            ("finance", "Finance Watcher", "Market watchlists, risk briefs, and finance monitoring. Trading remains disabled.", ["Finance Watcher Agent"], True),
            ("automation", "Automation", "n8n and workflow automation planning/execution with approval gates.", ["Automation Agent"], True),
            ("memory", "Memory / Learning", "Lessons, outcomes, preferences, scoring patterns, and agent learning.", ["Memory Learning Agent"], False),
        ]:
            store.save_division(Division(id=item[0], name=item[1], description=item[2], status="needs_setup" if item[4] else "active", agents=item[3], requiresSetup=item[4], createdAt=now, updatedAt=now))

    if not store.list_model_providers():
        for provider in [
            ModelProvider(id="openai-cloud", name="OpenAI / Cloud Model Provider", type="cloud", status="not_configured", supportsStreaming=True, supportsToolUse=True, supportsVision=True, notes="Higher-capability reasoning provider. No paid calls are made until configured and approved."),
            ModelProvider(id="ollama-local", name="Ollama Local Model Provider", type="local", status="not_configured", supportsStreaming=True, notes="Local model provider stub. Health detection can be added later."),
            ModelProvider(id="codex-cli", name="Codex CLI Provider", type="coding_agent", status="not_configured", supportsCodeExecution=True, supportsToolUse=True, notes="Coding-specialized provider stub for Builder Agent."),
            ModelProvider(id="n8n-workflows", name="n8n Workflow Provider", type="workflow_engine", status="not_configured", supportsToolUse=True, notes="Workflow engine stub. No automations are deployed yet."),
            ModelProvider(id="openclaw-control", name="OpenClaw Remote Control Provider", type="workflow_engine", status="not_configured", supportsToolUse=True, supportsVision=True, notes="Remote control stub. Disabled until explicit integration."),
            ModelProvider(id="deterministic-local", name="Deterministic Local Runtime", type="local", status="connected", notes="Rule-based local fallback. No model call, no cost, no external API."),
        ]:
            store.save_model_provider(provider)

    profiles = [
            ("Alfonzo - Boss Agent", "Command", "Executive planning, orchestration, strategic review, and final judgment.", "openai-cloud", "highest-capability / executive reasoning", "deterministic-local", "local-orchestrator-rules", ["planning", "orchestration", "review"], "autonomous_safe_only", "medium", "low"),
            ("Critic / Risk Agent", "Command", "Risk, policy, quality, and approval checks.", "openai-cloud", "strong reasoning", "deterministic-local", "risk-rules", ["risk_review", "approval_check"], "autonomous_safe_only", "medium", "low"),
            ("Market Trends Agent", "Market Intelligence", "Trend summarization and opportunity classification.", "ollama-local", "mid-tier/local summarization", "deterministic-local", "rss-classifier", ["summarization", "classification"], "autonomous_safe_only", "low", "high"),
            ("Florida Local Business Scout", "Local Business", "Florida lead organization and source labeling.", "ollama-local", "research/classification model", "deterministic-local", "lead-scout-rules", ["lead_research", "classification"], "autonomous_safe_only", "low", "high"),
            ("Website Audit Agent", "Local Business", "Homepage audit plus deterministic analyzer.", "ollama-local", "small/mid analyzer", "deterministic-local", "homepage-audit-rules", ["website_audit", "scoring"], "autonomous_safe_only", "medium", "high"),
            ("Digital Presence Detective", "Local Business", "Classifies website, social, Google Business, and funnel signals.", "ollama-local", "small classification model", "deterministic-local", "presence-rules", ["classification", "scoring"], "autonomous_safe_only", "low", "high"),
            ("No-Website Opportunity Agent", "Local Business", "Scores no-website and unknown-website starter offers.", "ollama-local", "small scoring model", "deterministic-local", "no-website-rules", ["scoring", "offer_support"], "autonomous_safe_only", "low", "high"),
            ("Offer Strategy Agent", "Local Business", "Turns detected weaknesses into service offers.", "openai-cloud", "offer strategy model", "deterministic-local", "offer-template-rules", ["offer_generation"], "autonomous_safe_only", "low", "medium"),
            ("Outreach Draft Agent", "Local Business", "Creates draft-only outreach copy requiring approval before contact.", "openai-cloud", "writing model", "deterministic-local", "outreach-template-rules", ["drafting"], "assisted", "low", "medium"),
            ("E-Commerce Product Research Agent", "E-Commerce", "Product, market, and marketplace draft research.", "openai-cloud", "mid/high reasoning", "deterministic-local", "commerce-research-stub", ["product_research"], "autonomous_safe_only", "medium", "medium"),
            ("Listing Draft Agent", "E-Commerce", "Marketplace listing draft writing.", "openai-cloud", "writing model", "deterministic-local", "listing-template-stub", ["drafting"], "assisted", "low", "medium"),
            ("Content Strategy Agent", "Content Creation", "Content strategy and draft creation.", "openai-cloud", "creative/writing model", "deterministic-local", "content-template-stub", ["content_strategy", "drafting"], "assisted", "low", "medium"),
            ("Builder Agent", "Builder / Coding", "Code changes, tests, scaffolding, and build work.", "codex-cli", "Codex CLI", "deterministic-local", "coding-plan-stub", ["coding", "tests"], "approval_required", "low", "low"),
            ("Memory Learning Agent", "Memory / Learning", "Pattern summaries, lessons, and scoring memory.", "ollama-local", "small/mid summarization", "deterministic-local", "memory-summary-rules", ["summarization", "learning"], "autonomous_safe_only", "low", "high"),
    ]
    existing_profile_names = {profile.agentName for profile in store.list_runtime_profiles()}
    for item in profiles:
        if item[0] not in existing_profile_names:
            store.create_runtime_profile(
                AgentRuntimeProfileCreate(
                    agentName=item[0], division=item[1], role=item[2],
                    preferredModelProvider=item[3], preferredModel=item[4],
                    fallbackModelProvider=item[5], fallbackModel=item[6],
                    taskTypes=item[7], autonomyLevel=item[8],
                    maxRiskAllowedWithoutApproval=item[9], costSensitivity=item[10],
                    toolPermissions=["local_state", "activity_log"], memoryAccessLevel="read_write",
                )
            )


def route_model(store: SQLiteStore, request: ModelRouteRequest) -> ModelRouteDecision:
    ensure_runtime_defaults(store)
    profiles = store.list_runtime_profiles()
    profile = next((candidate for candidate in profiles if candidate.agentName == request.agentName), None)
    providers = {provider.id: provider for provider in store.list_model_providers()}
    fallback_used = False

    if profile and profile.enabled:
        selected_provider = profile.preferredModelProvider
        selected_model = profile.preferredModel
        provider = providers.get(selected_provider)
        reason = f"Preferred runtime for {profile.agentName} in {profile.division}."
        route_feedback = [
            feedback for feedback in store.list_route_feedback()
            if feedback.agentName == request.agentName
            and feedback.taskType == request.taskType
            and feedback.selectedProvider == selected_provider
            and feedback.rating in NEGATIVE_ROUTE_RATINGS
        ]
        if route_feedback:
            fallback_used = True
            selected_provider = profile.fallbackModelProvider
            selected_model = profile.fallbackModel
            reason = "Past route feedback was negative for this provider/task; using fallback unless a stronger provider is explicitly configured."
        if provider is None or provider.status != "connected":
            fallback_used = True
            selected_provider = profile.fallbackModelProvider
            selected_model = profile.fallbackModel
            reason = "Preferred provider is not connected/configured; using deterministic local fallback. No paid or cloud model call made."
    else:
        fallback_used = True
        selected_provider = "deterministic-local"
        selected_model = "local-stub"
        reason = "No enabled runtime profile matched; using deterministic local fallback."

    if selected_provider.startswith("openai") and providers.get(selected_provider, None) and providers[selected_provider].status != "connected":
        fallback_used = True
        selected_provider = "deterministic-local"
        selected_model = "local-stub"
        reason = "Cloud provider is not configured; router refused silent paid/cloud escalation."

    decision = ModelRouteDecision(
        id=new_id(),
        agentName=request.agentName,
        taskType=request.taskType,
        selectedProvider=selected_provider,
        selectedModel=selected_model,
        reason=reason,
        fallbackUsed=fallback_used,
        estimatedCostLevel="low" if selected_provider == "deterministic-local" else request.costSensitivity,
        riskLevel=request.riskLevel,
        createdAt=now_iso(),
    )
    return store.save_model_route_decision(decision)
