from __future__ import annotations

from .agents import get_agent_registry
from .models import (
    AgentRuntimeProfile,
    AgentRuntimeProfileCreate,
    CostCheckRequest,
    Division,
    ModelProvider,
    ModelRouteDecision,
    ModelRouteRequest,
)
from .ollama_client import OllamaClient
from .openai_provider import ensure_openai_settings, openai_status
from .cost_governance import check_cost, ensure_cost_defaults
from .execution_intelligence import (
    apply_mode_to_role,
    choose_best_local_model,
    ensure_execution_settings,
    provider_status,
    role_for_agent,
    settings_for_role,
)
from .model_roles import ensure_model_role_defaults, role_name_for_agent_task
from .real_data import ensure_real_data_settings
from .storage import SQLiteStore
from .utils import new_id, now_iso

NEGATIVE_ROUTE_RATINGS = {"bad_route", "too_expensive", "too_weak", "too_slow", "failed"}


def ensure_runtime_defaults(store: SQLiteStore) -> None:
    existing_agents = {agent.id for agent in store.list_agents()}
    for agent in get_agent_registry():
        if agent.id not in existing_agents:
            store.save_agent(agent)

    now = now_iso()
    existing_divisions = {division.id for division in store.list_divisions()}
    for item in [
            ("command", "Command", "Executive planning, orchestration, approvals, and final judgment.", ["Alfonzo - Boss Agent", "Critic / Risk Agent"], False),
            ("local-business", "Local Business", "Florida and future local-business lead intelligence workflows.", ["Florida Local Business Scout", "Digital Presence Detective", "Website Audit Agent", "Service Asset Builder Agent", "QA/Test Agent"], False),
            ("ecommerce", "E-Commerce", "Researches, validates, scores, and drafts product opportunities for Etsy, Printify, Shopify, and dropshipping. Live integrations are not configured.", ["E-Commerce Product Trend Scout", "Niche Validation Agent", "Printify Product Concept Agent", "Etsy Listing Draft Agent", "IP / Trademark Risk Agent"], True),
            ("content", "Content Creation", "Content strategy, drafts, repurposing, and publishing preparation.", ["Content Strategy Agent"], True),
            ("market-intel", "Market Intelligence", "Trends, news, competitive signals, and opportunity research.", ["Market Trends Agent"], False),
            ("builder", "Builder / Coding", "Codex-backed software build, test, and refactor missions.", ["Builder Agent"], True),
            ("finance", "Finance Watcher", "Market watchlists, risk briefs, and finance monitoring. Trading remains disabled.", ["Finance Watcher Agent"], True),
            ("automation", "Automation", "n8n and workflow automation planning/execution with approval gates.", ["Automation Agent"], True),
            ("mail-admin", "Mail / Admin", "Inbox summaries, reply drafts, follow-up tasks, scheduling prep, and approval-gated admin workflows.", ["Mail Triage Agent", "Email Draft Agent", "Admin Task Agent", "Inbox Summary Agent", "Mail Risk / Compliance Agent"], True),
            ("memory", "Memory / Learning", "Lessons, outcomes, preferences, scoring patterns, and agent learning.", ["Memory Learning Agent"], False),
    ]:
        if item[0] not in existing_divisions:
            store.save_division(Division(id=item[0], name=item[1], description=item[2], status="needs_setup" if item[4] else "active", agents=item[3], requiresSetup=item[4], createdAt=now, updatedAt=now))
        elif item[0] in {"ecommerce", "local-business"}:
            current = next((division for division in store.list_divisions() if division.id == "ecommerce"), None)
            if item[0] == "local-business":
                current = next((division for division in store.list_divisions() if division.id == "local-business"), None)
            if current is not None:
                store.save_division(current.model_copy(update={"description": item[2], "agents": item[3], "requiresSetup": item[4], "status": "needs_setup" if item[4] else "active", "updatedAt": now}))

    if not store.list_model_providers():
        for provider in [
            ModelProvider(id="openai-cloud", name="OpenAI / Cloud Model Provider", type="cloud", status="not_configured", supportsStreaming=True, supportsToolUse=True, supportsVision=True, notes="Higher-capability reasoning provider. No paid calls are made until configured and approved."),
            ModelProvider(id="ollama-local", name="Ollama Local Model Provider", type="local", status="disconnected", supportsStreaming=True, notes="Local model provider. Health is checked against http://localhost:11434."),
            ModelProvider(id="codex-cli", name="Codex CLI Provider", type="coding_agent", status="not_configured", supportsCodeExecution=True, supportsToolUse=True, notes="Coding-specialized provider stub for Builder Agent."),
            ModelProvider(id="n8n-workflows", name="n8n Workflow Provider", type="workflow_engine", status="not_configured", supportsToolUse=True, notes="Workflow engine stub. No automations are deployed yet."),
            ModelProvider(id="openclaw-control", name="OpenClaw Remote Control Provider", type="workflow_engine", status="not_configured", supportsToolUse=True, supportsVision=True, notes="Remote control stub. Disabled until explicit integration."),
            ModelProvider(id="deterministic-local", name="Deterministic Local Runtime", type="local", status="connected", notes="Rule-based local fallback. No model call, no cost, no external API."),
        ]:
            store.save_model_provider(provider)

    profiles = [
            ("Alfonzo - Boss Agent", "Command", "Executive planning, orchestration, strategic review, and final judgment.", "ollama-local", "llama3.2:3b", "deterministic-local", "local-orchestrator-rules", ["planning", "orchestration", "review"], "autonomous_safe_only", "medium", "low"),
            ("Critic / Risk Agent", "Command", "Risk, policy, quality, and approval checks.", "ollama-local", "llama3.2:3b", "deterministic-local", "risk-rules", ["risk_review", "approval_check"], "autonomous_safe_only", "medium", "low"),
            ("Market Trends Agent", "Market Intelligence", "Trend summarization and opportunity classification.", "deterministic-local", "rss-classifier", "deterministic-local", "rss-classifier", ["summarization", "classification"], "autonomous_safe_only", "low", "high"),
            ("Florida Local Business Scout", "Local Business", "Florida lead organization and source labeling.", "deterministic-local", "lead-scout-rules", "deterministic-local", "lead-scout-rules", ["lead_research", "classification"], "autonomous_safe_only", "low", "high"),
            ("Website Audit Agent", "Local Business", "Homepage audit plus deterministic analyzer.", "deterministic-local", "homepage-audit-rules", "deterministic-local", "homepage-audit-rules", ["website_audit", "scoring"], "autonomous_safe_only", "medium", "high"),
            ("Digital Presence Detective", "Local Business", "Classifies website, social, Google Business, and funnel signals.", "deterministic-local", "presence-rules", "deterministic-local", "presence-rules", ["classification", "scoring"], "autonomous_safe_only", "low", "high"),
            ("No-Website Opportunity Agent", "Local Business", "Scores no-website and unknown-website starter offers.", "deterministic-local", "no-website-rules", "deterministic-local", "no-website-rules", ["scoring", "offer_support"], "autonomous_safe_only", "low", "high"),
            ("Offer Strategy Agent", "Local Business", "Turns detected weaknesses into service offers.", "deterministic-local", "offer-template-rules", "deterministic-local", "offer-template-rules", ["offer_generation"], "autonomous_safe_only", "low", "medium"),
            ("Service Asset Builder Agent", "Local Business", "Creates local service briefs, landing page copy, homepage outlines, social plans, and implementation checklists.", "deterministic-local", "service-asset-rules", "deterministic-local", "service-asset-rules", ["asset_drafting", "local_build"], "assisted", "medium", "medium"),
            ("QA/Test Agent", "Command", "Verifies artifacts before Alfonzo review and flags missing evidence, weak CTAs, tone issues, and hallucinated claims.", "deterministic-local", "qa-review-rules", "deterministic-local", "qa-review-rules", ["qa", "review"], "autonomous_safe_only", "medium", "medium"),
            ("Outreach Draft Agent", "Local Business", "Creates draft-only outreach copy requiring approval before contact.", "deterministic-local", "outreach-template-rules", "deterministic-local", "outreach-template-rules", ["drafting"], "assisted", "low", "medium"),
            ("E-Commerce Product Research Agent", "E-Commerce", "Product, market, and marketplace draft research.", "openai-cloud", "mid/high reasoning", "deterministic-local", "commerce-research-stub", ["product_research"], "autonomous_safe_only", "medium", "medium"),
            ("Listing Draft Agent", "E-Commerce", "Marketplace listing draft writing.", "openai-cloud", "writing model", "deterministic-local", "listing-template-stub", ["drafting"], "assisted", "low", "medium"),
            ("E-Commerce Product Trend Scout", "E-Commerce", "Identifies product and niche opportunity signals for marketplace draft workflows.", "deterministic-local", "commerce-trend-rules", "deterministic-local", "commerce-trend-rules", ["product_research", "classification"], "autonomous_safe_only", "medium", "high"),
            ("Niche Validation Agent", "E-Commerce", "Scores niche demand, competition, difficulty, platform fit, and profitability assumptions.", "deterministic-local", "niche-validation-rules", "deterministic-local", "niche-validation-rules", ["validation", "scoring"], "autonomous_safe_only", "medium", "high"),
            ("AI Dropshipping Research Agent", "E-Commerce", "Evaluates dropshipping angles in research mode. Supplier contact and orders remain blocked.", "deterministic-local", "dropshipping-research-rules", "deterministic-local", "dropshipping-research-rules", ["research", "supplier_risk"], "assisted", "medium", "high"),
            ("Printify Product Concept Agent", "E-Commerce", "Creates print-on-demand product concepts without creating live Printify products.", "deterministic-local", "printify-concept-rules", "deterministic-local", "printify-concept-rules", ["concept_generation", "drafting"], "assisted", "medium", "medium"),
            ("Etsy Listing Draft Agent", "E-Commerce", "Creates Etsy listing copy, bullets, keywords, and tags in draft mode only.", "deterministic-local", "etsy-listing-rules", "deterministic-local", "etsy-listing-rules", ["listing_draft", "seo"], "assisted", "low", "medium"),
            ("Shopify Store Planning Agent", "E-Commerce", "Plans Shopify product pages and store structure without touching live stores.", "deterministic-local", "shopify-planning-rules", "deterministic-local", "shopify-planning-rules", ["store_planning"], "assisted", "medium", "medium"),
            ("E-Commerce Pricing Agent", "E-Commerce", "Creates pricing and margin estimates with explicit assumptions.", "deterministic-local", "pricing-estimate-rules", "deterministic-local", "pricing-estimate-rules", ["pricing", "margin"], "autonomous_safe_only", "low", "high"),
            ("SEO Tags Agent", "E-Commerce", "Creates marketplace SEO keywords and tags for drafts.", "deterministic-local", "seo-tags-rules", "deterministic-local", "seo-tags-rules", ["seo", "classification"], "autonomous_safe_only", "low", "high"),
            ("IP / Trademark Risk Agent", "E-Commerce", "Runs heuristic IP/trademark risk screens and blocks legal certainty claims.", "deterministic-local", "ip-risk-heuristic-rules", "deterministic-local", "ip-risk-heuristic-rules", ["risk_review", "policy"], "autonomous_safe_only", "medium", "high"),
            ("E-Commerce Critic Agent", "E-Commerce", "Reviews product ideas for commodity risk, low margin, weak demand, and unsafe action requests.", "deterministic-local", "commerce-critic-rules", "deterministic-local", "commerce-critic-rules", ["risk_review", "quality_review"], "autonomous_safe_only", "medium", "medium"),
            ("Content Strategy Agent", "Content Creation", "Content strategy and draft creation.", "deterministic-local", "content-template-stub", "deterministic-local", "content-template-stub", ["content_strategy", "drafting"], "assisted", "low", "medium"),
            ("Builder Agent", "Builder / Coding", "Code changes, tests, scaffolding, and build work.", "codex-cli", "Codex CLI", "deterministic-local", "coding-plan-stub", ["coding", "tests"], "approval_required", "low", "low"),
            ("Memory Learning Agent", "Memory / Learning", "Pattern summaries, lessons, and scoring memory.", "deterministic-local", "memory-summary-rules", "deterministic-local", "memory-summary-rules", ["summarization", "learning"], "autonomous_safe_only", "low", "high"),
            ("Mail Triage Agent", "Mail / Admin", "Classifies message summaries, urgency, category, and action requirements.", "deterministic-local", "mail-triage-rules", "deterministic-local", "mail-triage-rules", ["mail_triage", "classification"], "assisted", "medium", "high"),
            ("Email Draft Agent", "Mail / Admin", "Creates local reply drafts. Sending requires approval and provider configuration.", "deterministic-local", "email-draft-rules", "deterministic-local", "email-draft-rules", ["drafting", "reply"], "assisted", "low", "medium"),
            ("Follow-Up Agent", "Mail / Admin", "Creates follow-up reminders and next-action lists from admin context.", "deterministic-local", "follow-up-rules", "deterministic-local", "follow-up-rules", ["follow_up", "task_creation"], "assisted", "low", "high"),
            ("Admin Task Agent", "Mail / Admin", "Creates local admin tasks and reminders.", "deterministic-local", "admin-task-rules", "deterministic-local", "admin-task-rules", ["task_creation"], "autonomous_safe_only", "medium", "high"),
            ("Inbox Summary Agent", "Mail / Admin", "Summarizes message batches into a practical inbox brief.", "deterministic-local", "inbox-summary-rules", "deterministic-local", "inbox-summary-rules", ["summarization"], "assisted", "medium", "high"),
            ("Outreach Review Agent", "Mail / Admin", "Reviews outbound drafts for tone, clarity, and risk.", "deterministic-local", "outreach-review-rules", "deterministic-local", "outreach-review-rules", ["risk_review", "draft_review"], "assisted", "medium", "medium"),
            ("Mail Risk / Compliance Agent", "Mail / Admin", "Blocks unsafe sending and flags sensitive external communication risks.", "deterministic-local", "mail-risk-rules", "deterministic-local", "mail-risk-rules", ["risk_review", "approval_check"], "autonomous_safe_only", "medium", "medium"),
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
    _migrate_runtime_profiles(store)
    ensure_execution_settings(store)
    ensure_openai_settings(store)
    ensure_model_role_defaults(store)
    ensure_cost_defaults(store)
    ensure_real_data_settings(store)
    refresh_model_provider_statuses(store)
    store.save_app_setting("system.last_initialized_at", now_iso())


def refresh_model_provider_statuses(store: SQLiteStore) -> list[ModelProvider]:
    ensure_runtime_defaults_without_refresh(store)
    providers = {provider.id: provider for provider in store.list_model_providers()}
    ollama_client = OllamaClient()
    ollama_health = ollama_client.health()
    ollama_provider = providers.get("ollama-local")
    if ollama_provider is not None:
        providers["ollama-local"] = store.save_model_provider(
            ollama_provider.model_copy(
                update={
                    "status": ollama_health.status,
                    "notes": ollama_health.detail,
                }
            )
        )
    openai_provider = providers.get("openai-cloud")
    if openai_provider is not None:
        status = openai_status(store)
        providers["openai-cloud"] = store.save_model_provider(
            openai_provider.model_copy(
                update={
                    "status": status.status,
                    "notes": status.detail,
                }
            )
        )
    return list(providers.values())


def ensure_runtime_defaults_without_refresh(store: SQLiteStore) -> None:
    if not store.list_divisions() or not store.list_model_providers() or not store.list_runtime_profiles():
        ensure_runtime_defaults(store)


def _migrate_runtime_profiles(store: SQLiteStore) -> None:
    ollama_first_agents = {
        "Alfonzo - Boss Agent",
        "Critic / Risk Agent",
    }
    deterministic_default_agents = {
        "Market Trends Agent": "rss-classifier",
        "Florida Local Business Scout": "lead-scout-rules",
        "Website Audit Agent": "homepage-audit-rules",
        "Digital Presence Detective": "presence-rules",
        "No-Website Opportunity Agent": "no-website-rules",
        "Offer Strategy Agent": "offer-template-rules",
        "Outreach Draft Agent": "outreach-template-rules",
        "Content Strategy Agent": "content-template-stub",
        "Memory Learning Agent": "memory-summary-rules",
    }
    for profile in store.list_runtime_profiles():
        if profile.agentName in ollama_first_agents and (
            profile.preferredModelProvider == "openai-cloud" or ":" not in profile.preferredModel
        ):
            store.save_runtime_profile(
                profile.model_copy(
                    update={
                        "preferredModelProvider": "ollama-local",
                        "preferredModel": "llama3.2:3b",
                        "updatedAt": now_iso(),
                    }
                )
            )
        if profile.agentName in deterministic_default_agents and profile.preferredModelProvider != "deterministic-local":
            store.save_runtime_profile(
                profile.model_copy(
                    update={
                        "preferredModelProvider": "deterministic-local",
                        "preferredModel": deterministic_default_agents[profile.agentName],
                        "updatedAt": now_iso(),
                    }
                )
            )


def route_model(store: SQLiteStore, request: ModelRouteRequest) -> ModelRouteDecision:
    ensure_runtime_defaults(store)
    settings = ensure_execution_settings(store)
    providers_list = refresh_model_provider_statuses(store)
    profiles = store.list_runtime_profiles()
    profile = next((candidate for candidate in profiles if candidate.agentName == request.agentName), None)
    providers = {provider.id: provider for provider in providers_list}
    ollama_health = OllamaClient().health()
    available_models = [model.name for model in ollama_health.models]
    profile_division = profile.division if profile else "Unknown"
    role = role_for_agent(request.agentName, profile_division, request.taskType)
    model_role = role_name_for_agent_task(request.agentName, profile_division, request.taskType)
    role_config = next((config for config in store.list_model_role_configs() if config.roleName == model_role), None)
    role_settings = apply_mode_to_role(settings, role, settings_for_role(settings, role))
    openai_settings = ensure_openai_settings(store)
    openai = openai_status(store)
    live_settings = store.get_live_operations_settings()
    live_mode = live_settings.mode if live_settings else "development"
    cloud_task = request.taskType in {
        "mission_planning",
        "strategic_review",
        "final_summary",
        "autonomous_planning",
        "autonomous_run",
        "orchestration",
        "command_center",
    }
    if role_config and role_config.enabled and settings.mode not in {"fallback_only", "local_only"}:
        role_settings.update(
            {
                "provider": role_config.primaryProvider,
                "model": role_config.primaryModel,
                "enabled": True,
                "settingInfluence": f"ModelRoleConfig {role_config.roleName} selected {role_config.primaryProvider}/{role_config.primaryModel}.",
            }
        )
    if live_mode == "live_pilot" and role not in {"alfonzo", "critic"}:
        allowlisted = live_settings and request.agentName in live_settings.cloudSubAgentAllowlist
        if not (live_settings and live_settings.enableCloudForSubAgents and allowlisted):
            role_settings.update(
                {
                    "provider": role_config.fallbackProvider if role_config else "deterministic-local",
                    "model": role_config.fallbackModel if role_config else settings.defaultModel,
                    "enabled": True,
                    "settingInfluence": "Live Pilot preserves budget: sub-agent cloud fanout is disabled unless explicitly allowlisted.",
                }
            )
    if settings.mode not in {"local_only", "fallback_only"} and openai_settings.enabled:
        if role == "alfonzo" and openai_settings.allowCloudForAlfonzo and cloud_task:
            role_settings.update(
                {
                    "provider": "openai-cloud",
                    "model": openai_settings.alfonzoModel,
                    "enabled": True,
                    "settingInfluence": (
                        f"{settings.mode} mode permits cloud for Alfonzo executive tasks; "
                        f"OpenAI configured={openai.configured}, keyPresent={openai.apiKeyPresent}."
                    ),
                }
            )
        elif role == "critic" and openai_settings.allowCloudForCritic:
            role_settings.update(
                {
                    "provider": "openai-cloud",
                    "model": openai_settings.criticModel,
                    "enabled": True,
                    "settingInfluence": (
                        f"{settings.mode} mode permits cloud for Critic/Risk; "
                        f"OpenAI configured={openai.configured}, keyPresent={openai.apiKeyPresent}."
                    ),
                }
            )
        elif role not in {"alfonzo", "critic"} and openai_settings.allowCloudForSubAgents:
            role_settings.update(
                {
                    "provider": "openai-cloud",
                    "model": openai_settings.defaultModel,
                    "enabled": True,
                    "settingInfluence": "Cloud sub-agent routing was explicitly enabled by OpenAI provider settings.",
                }
            )
    fallback_used = False
    execution_mode = "real_model"
    warning = None
    fallback_reason = None
    cost_decision = None
    estimated_cost_usd = None
    role_config_influence = (
        f"{role_config.roleName}: {role_config.primaryProvider}/{role_config.primaryModel}; fallback {role_config.fallbackProvider}/{role_config.fallbackModel}."
        if role_config else None
    )
    cost_governance_influence = None
    provider_health = "not_configured"
    model_availability = "not_checked"
    setting_influence = role_settings.get("settingInfluence", f"{settings.mode} mode selected role {role}.")
    timeout_seconds = int(role_settings["timeout"])
    expected_speed = "unknown"
    expected_quality = "medium"

    if profile is None or not profile.enabled:
        fallback_used = True
        selected_provider = "deterministic-local"
        selected_model = "local-stub"
        reason = "No enabled runtime profile matched; using deterministic local fallback."
        fallback_reason = reason
        execution_mode = "deterministic_fallback"
    elif not role_settings["enabled"]:
        fallback_used = True
        selected_provider = "deterministic-local"
        selected_model = profile.fallbackModel or settings.defaultModel
        reason = f"{request.agentName} routed to deterministic fallback. {setting_influence}"
        fallback_reason = setting_influence
        execution_mode = "deterministic_fallback"
    else:
        selected_provider = str(role_settings["provider"])
        selected_model = str(role_settings["model"])
        provider_health = provider_status(providers_list, selected_provider)
        reason = f"{request.agentName} matched {role} role. {setting_influence}"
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
            reason = "Past route feedback was negative for this provider/task; using deterministic fallback until route quality improves."
            execution_mode = "deterministic_fallback"
            warning = "Route feedback lowered this provider priority."
            fallback_reason = warning
        elif settings.mode == "local_only" and selected_provider.startswith("openai"):
            fallback_used = True
            selected_provider = "deterministic-local"
            selected_model = settings.defaultModel
            reason = "local_only mode blocks cloud providers; using deterministic fallback."
            execution_mode = "deterministic_fallback"
            warning = "Cloud provider blocked by local_only mode."
            fallback_reason = warning
        elif selected_provider.startswith("openai") and not (openai_settings.enabled and openai.apiKeyPresent):
            fallback_used = True
            if role_config and role_config.secondaryProvider == "ollama-local" and ollama_health.available and role_config.secondaryModel in available_models:
                selected_provider = role_config.secondaryProvider
                selected_model = role_config.secondaryModel
                execution_mode = "real_model"
                fallback_used = False
                provider_health = "connected"
                model_availability = "available"
                warning = "OpenAI unavailable; using configured Ollama secondary provider."
                fallback_reason = warning
                reason = (
                    "OpenAI is not enabled/configured, so Model Router selected the configured Ollama secondary provider. "
                    f"OpenAI enabled={openai_settings.enabled}, keyPresent={openai.apiKeyPresent}."
                )
                expected_speed = "moderate"
                expected_quality = "high" if role in {"alfonzo", "critic"} else "medium"
                cost_governance_influence = "No cloud cost expected for Ollama secondary route."
                cost_decision = None
                estimated_cost_usd = 0.0
            else:
                selected_provider = role_config.fallbackProvider if role_config else "deterministic-local"
                selected_model = role_config.fallbackModel if role_config else settings.defaultModel
                execution_mode = "deterministic_fallback"
                warning = "Paid/cloud provider not configured."
                fallback_reason = warning
                reason = (
                    "Cloud provider is not enabled/configured; router refused silent paid/cloud escalation. "
                    f"OpenAI enabled={openai_settings.enabled}, keyPresent={openai.apiKeyPresent}."
                )
            reason = (
                reason
            )
        elif selected_provider.startswith("openai"):
            provider_health = openai.status
            model_availability = "configured"
            expected_speed = "moderate"
            expected_quality = "high"
            reason += " Cloud routing allowed explicitly; no cloud call occurs until Agent Executor runs this task."
            cost_decision = check_cost(
                store,
                CostCheckRequest(
                    provider=selected_provider,
                    model=selected_model,
                    agentName=request.agentName,
                    taskType=request.taskType,
                    inputCharacters=role_config.maxInputCharacters if role_config else settings.maxPromptCharacters,
                    outputCharacters=role_config.maxOutputCharacters if role_config else settings.maxOutputCharacters,
                ),
            )
            estimated_cost_usd = cost_decision.estimatedCostUsd
            cost_governance_influence = cost_decision.reason
            if cost_decision.decision in {"blocked_budget_exceeded", "approval_required"}:
                fallback_used = True
                if role_config and role_config.secondaryProvider == "ollama-local" and ollama_health.available and role_config.secondaryModel in available_models:
                    selected_provider = role_config.secondaryProvider
                    selected_model = role_config.secondaryModel
                    execution_mode = "real_model"
                    fallback_used = False
                    provider_health = "connected"
                    model_availability = "available"
                else:
                    selected_provider = role_config.fallbackProvider if role_config else "deterministic-local"
                    selected_model = role_config.fallbackModel if role_config else settings.defaultModel
                    execution_mode = "deterministic_fallback"
                reason = f"Cost governance blocked OpenAI route: {cost_decision.reason}"
                warning = "Cloud model blocked by cost governance."
                fallback_reason = warning
            elif cost_decision.decision == "allowed_with_warning":
                warning = cost_decision.reason
        elif selected_provider == "ollama-local":
            provider_health = "connected" if ollama_health.available else ollama_health.status
            if not ollama_health.available:
                fallback_used = True
                selected_provider = "deterministic-local"
                selected_model = role_config.fallbackModel if role_config else settings.defaultModel
                reason = "Ollama is disconnected; using deterministic fallback. No paid or cloud model call made."
                execution_mode = "deterministic_fallback"
                warning = "Ollama disconnected."
                fallback_reason = warning
                model_availability = "unavailable_provider"
            elif not available_models:
                fallback_used = True
                selected_provider = "deterministic-local"
                selected_model = role_config.fallbackModel if role_config else settings.defaultModel
                reason = "Ollama is connected but no local models are installed; using deterministic fallback."
                execution_mode = "deterministic_fallback"
                warning = "No Ollama models found."
                fallback_reason = warning
                model_availability = "no_models"
            elif selected_model not in available_models:
                if settings.enableFallbackOnModelMissing:
                    fallback_used = True
                    selected_provider = "deterministic-local"
                    selected_model = role_config.fallbackModel if role_config else settings.defaultModel
                    reason = f"Configured model is missing. Installed models: {', '.join(available_models)}. Using fallback."
                    execution_mode = "deterministic_fallback"
                    warning = "Configured local model missing."
                    fallback_reason = warning
                    model_availability = "missing"
                else:
                    selected_model = choose_best_local_model(available_models)
                    reason = f"Configured model missing; routed to available model {selected_model} because fallback-on-missing is disabled."
                    model_availability = "substituted"
            else:
                model_availability = "available"
                expected_speed = "moderate"
                expected_quality = "high" if role in {"alfonzo", "critic"} else "medium"
        elif selected_provider == "deterministic-local":
            fallback_used = True
            execution_mode = "deterministic_fallback"
            provider_health = "connected"
            model_availability = "local_rules"
            expected_speed = "fast"
            expected_quality = "medium"
        elif provider_health != "connected":
            fallback_used = True
            selected_provider = "deterministic-local"
            selected_model = role_config.fallbackModel if role_config else settings.defaultModel
            reason = "Preferred provider is not connected/configured; using deterministic local fallback."
            execution_mode = "deterministic_fallback"
            warning = "Provider unavailable."
            fallback_reason = warning

    if role == "alfonzo" and cloud_task and live_mode in {"guided_live", "live_safe", "live_pilot"}:
        if live_settings and live_settings.requireOpenAIForAlfonzo and selected_provider != "openai-cloud":
            selected_provider = "openai-cloud"
            selected_model = openai_settings.alfonzoModel
            execution_mode = "blocked_missing_provider"
            fallback_used = False
            provider_health = openai.status
            model_availability = "blocked"
            reason = "Live Operations requires OpenAI for Alfonzo, but OpenAI is not configured/enabled/allowed. Execution blocked instead of falling back."
            warning = "OpenAI required for Alfonzo."
        elif selected_provider == "deterministic-local" and live_settings and live_settings.allowEmergencyFallback:
            execution_mode = "deterministic_emergency_fallback"
            warning = warning or "Live Operations used deterministic emergency fallback."
            fallback_reason = fallback_reason or warning

    if selected_provider == "openai-cloud" and execution_mode == "real_model":
        execution_mode = "openai_live"
    elif selected_provider == "ollama-local" and execution_mode == "real_model":
        execution_mode = "ollama_local"
    elif selected_provider == "deterministic-local" and execution_mode == "deterministic_fallback" and live_mode in {"guided_live", "live_safe", "live_pilot"}:
        execution_mode = "deterministic_emergency_fallback"

    if selected_provider == "deterministic-local":
        expected_speed = "fast"
        expected_quality = "medium" if role in {"research", "drafting", "operational"} else "low"
        provider_health = "connected"
        if model_availability == "not_checked":
            model_availability = "local_rules"

    decision = ModelRouteDecision(
        id=new_id(),
        agentName=request.agentName,
        taskType=request.taskType,
        selectedProvider=selected_provider,
        selectedModel=selected_model,
        executionMode=execution_mode,
        reason=reason,
        fallbackUsed=fallback_used,
        estimatedCostLevel="low" if selected_provider == "deterministic-local" else request.costSensitivity,
        riskLevel=request.riskLevel,
        settingInfluence=setting_influence,
        providerHealthAtDecision=provider_health,
        modelAvailabilityAtDecision=model_availability,
        timeoutSeconds=timeout_seconds,
        expectedSpeed=expected_speed,
        expectedQuality=expected_quality,
        warning=warning,
        modelRole=model_role,
        costDecision=cost_decision.decision if cost_decision else None,
        estimatedCostUsd=estimated_cost_usd,
        fallbackReason=fallback_reason,
        roleConfigInfluence=role_config_influence,
        costGovernanceInfluence=cost_governance_influence,
        createdAt=now_iso(),
    )
    return store.save_model_route_decision(decision)
