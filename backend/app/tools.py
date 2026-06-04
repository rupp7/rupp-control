from __future__ import annotations

from typing import Iterable, List

from .models import (
    ApprovalGate,
    RiskLevel,
    ToolAccessCheckRequest,
    ToolAccessDecision,
    ToolDefinition,
    ToolExecutionRecord,
    ToolExecutionRequest,
    ToolPermission,
)
from .gmail_provider import gmail_status
from .ollama_client import OllamaClient
from .slack_provider import token_config
from .storage import SQLiteStore
from .utils import new_id, now_iso


RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "critical": 4}


def ensure_tool_defaults(store: SQLiteStore) -> None:
    now = now_iso()
    existing = {tool.id: tool for tool in store.list_tool_definitions()}
    for tool in _default_tools(now):
        dynamic_status = _health_status(store, tool.id, tool.status)
        dynamic_configured = _dynamic_configured(store, tool.id, tool.configured)
        dynamic_notes = _dynamic_notes(store, tool.id, tool.notes)
        tool = tool.model_copy(update={"status": dynamic_status, "configured": dynamic_configured, "notes": dynamic_notes})
        current = existing.get(tool.id)
        if current is None:
            store.save_tool_definition(tool)
        else:
            update = {
                "lastHealthCheckAt": now,
                "status": dynamic_status,
                "riskLevel": tool.riskLevel,
                "autonomyLevel": tool.autonomyLevel,
                "allowedAgents": tool.allowedAgents,
                "allowedDivisions": tool.allowedDivisions,
                "requiredCapabilities": tool.requiredCapabilities,
                "requiresApprovalForUse": tool.requiresApprovalForUse,
                "requiresApprovalForExternalAction": tool.requiresApprovalForExternalAction,
                "readOnly": tool.readOnly,
                "draftOnly": tool.draftOnly,
                "writeEnabled": tool.writeEnabled,
                "destructive": tool.destructive,
                "externalFacing": tool.externalFacing,
                "paidAction": tool.paidAction,
                "credentialRequired": tool.credentialRequired,
                "configured": dynamic_configured,
                "notes": dynamic_notes,
                "updatedAt": now,
            }
            store.save_tool_definition(current.model_copy(update=update))

    existing_permissions = {permission.id for permission in store.list_tool_permissions()}
    for permission in _default_permissions(now):
        if permission.id not in existing_permissions:
            store.save_tool_permission(permission)


def check_tool_access(store: SQLiteStore, request: ToolAccessCheckRequest) -> ToolAccessDecision:
    ensure_tool_defaults(store)
    now = now_iso()
    tool = store.get_tool_definition(request.toolId)
    if tool is None:
        return _save_decision(
            store,
            tool_id=request.toolId,
            tool_name=request.toolId,
            agent_name=request.agentName,
            requested_action=request.requestedAction,
            decision="blocked",
            reason="Tool is not registered.",
            risk_level=request.riskLevel,
            created_at=now,
        )

    permission = _matching_permission(store.list_tool_permissions(), tool.id, request.agentName, request.division)
    decision, reason = _evaluate_access(tool, permission, request)
    return _save_decision(
        store,
        tool_id=tool.id,
        tool_name=tool.name,
        agent_name=request.agentName,
        requested_action=request.requestedAction,
        decision=decision,
        reason=reason,
        risk_level=max_risk(tool.riskLevel, request.riskLevel),
        created_at=now,
    )


def execute_tool(store: SQLiteStore, request: ToolExecutionRequest) -> ToolExecutionRecord:
    decision = check_tool_access(store, request)
    tool = store.get_tool_definition(request.toolId)
    now = now_iso()
    if tool is None:
        return _record_execution(
            store,
            request,
            tool_name=request.toolId,
            status="blocked",
            output_preview="Tool is not registered.",
            error="Tool is not registered.",
            started_at=now,
        )

    approval_gate_id = None
    if decision.decision == "approval_required":
        gate = ApprovalGate(
            id=new_id(),
            missionPlanId=request.missionPlanId or "tool-access",
            missionStepId=request.missionStepId,
            approvalType="tool_use",
            reason=decision.reason,
            requestedAction=f"{request.agentName} requested {request.requestedAction} via {tool.name}.",
            status="pending",
            createdAt=now,
        )
        store.save_approval_gate(gate)
        approval_gate_id = gate.id
        return _record_execution(
            store,
            request,
            tool_name=tool.name,
            status="approval_required",
            output_preview=decision.reason,
            approval_gate_id=approval_gate_id,
            started_at=now,
        )

    if decision.decision == "blocked":
        return _record_execution(
            store,
            request,
            tool_name=tool.name,
            status="blocked",
            output_preview=decision.reason,
            error=decision.reason,
            started_at=now,
        )

    return _record_execution(
        store,
        request,
        tool_name=tool.name,
        status="completed",
        output_preview=_safe_output(tool.id, request.requestedAction),
        started_at=now,
    )


def tools_for_agent(store: SQLiteStore, agent_name: str, division: str) -> List[ToolDefinition]:
    ensure_tool_defaults(store)
    permissions = store.list_tool_permissions()
    allowed_ids = {
        permission.toolId
        for permission in permissions
        if permission.canUse and _permission_matches(permission, agent_name, division)
    }
    return [tool for tool in store.list_tool_definitions() if tool.id in allowed_ids]


def max_risk(first: RiskLevel, second: RiskLevel) -> RiskLevel:
    return first if RISK_ORDER[first] >= RISK_ORDER[second] else second


def _default_tools(now: str) -> List[ToolDefinition]:
    return [
        ToolDefinition(
            id="deterministic-local-reasoning",
            name="Deterministic Local Reasoning Tool",
            description="Local rule-based reasoning, classification, scoring support, and fallback execution.",
            category="reasoning",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["*"],
            allowedDivisions=["*"],
            requiredCapabilities=["reasoning", "classification"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=False,
            readOnly=True,
            configured=True,
            notes="Always available. Produces deterministic local output, not model output.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="ollama-local-model",
            name="Ollama Local Model Tool",
            description="Local model reasoning and drafting through Ollama when the daemon and model are available.",
            category="model_provider",
            status=_health_status(None, "ollama-local-model", "disconnected"),
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Alfonzo - Boss Agent", "Critic / Risk Agent", "Market Trends Agent", "Offer Strategy Agent", "Outreach Draft Agent", "Memory Learning Agent"],
            allowedDivisions=["Command", "Market Intelligence", "Local Business", "Memory / Learning"],
            requiredCapabilities=["reasoning", "drafting", "summarization"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            draftOnly=True,
            configured=_ollama_available(),
            notes="Local-only model execution. No external side effects.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="website-homepage-fetch",
            name="Website Homepage Fetch Tool",
            description="Fetches one public homepage with timeout for website audit support. No crawling.",
            category="research",
            status="available",
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Website Audit Agent", "Digital Presence Detective"],
            allowedDivisions=["Local Business"],
            requiredCapabilities=["public_read", "website_audit"],
            requiresApprovalForUse=False,
            readOnly=True,
            configured=True,
            notes="Homepage-only public read with conservative timeout.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="rss-news-fetch",
            name="RSS / News Fetch Tool",
            description="Reads public RSS/news-style feeds with conservative limits.",
            category="research",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["News / Intel Agent", "Market Trends Agent", "Research Agent"],
            allowedDivisions=["Market Intelligence"],
            requiredCapabilities=["rss", "summarization"],
            requiresApprovalForUse=False,
            readOnly=True,
            configured=True,
            notes="Public feed read only. No paid APIs.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="local-database",
            name="Local Database Tool",
            description="Reads and writes Mission Control operational records in local SQLite.",
            category="storage",
            status="available",
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["*"],
            allowedDivisions=["*"],
            requiredCapabilities=["storage"],
            requiresApprovalForUse=False,
            readOnly=False,
            writeEnabled=True,
            configured=True,
            notes="Normal operational writes are safe. Destructive reset is separate and approval-gated.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="backup-export",
            name="Backup / Export Tool",
            description="Creates local backups and JSON exports of operational records.",
            category="system",
            status="available",
            riskLevel="medium",
            autonomyLevel="approval_required",
            allowedAgents=["Alfonzo - Boss Agent", "Memory Agent", "Memory Learning Agent"],
            allowedDivisions=["Command", "Memory / Learning"],
            requiredCapabilities=["backup", "export"],
            requiresApprovalForUse=True,
            readOnly=True,
            configured=True,
            notes="Export may expose operational data. Reset remains destructive and explicitly confirmed.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="codex-cli",
            name="Codex CLI Tool",
            description="Future coding agent integration. Planning is allowed; file edits require approval.",
            category="coding",
            status="not_configured",
            riskLevel="high",
            autonomyLevel="approval_required",
            allowedAgents=["Builder Agent"],
            allowedDivisions=["Builder / Coding"],
            requiredCapabilities=["coding"],
            requiresApprovalForUse=True,
            readOnly=True,
            draftOnly=True,
            writeEnabled=False,
            notes="Not configured for automatic execution.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="email-read",
            name="Email Read Tool",
            description="Reads recent mailbox summaries only after a mail provider is explicitly configured.",
            category="email",
            status="not_configured",
            riskLevel="medium",
            autonomyLevel="manual_only",
            allowedAgents=["Mail Triage Agent", "Inbox Summary Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["email_read", "summarization"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=False,
            readOnly=True,
            credentialRequired=True,
            configured=False,
            notes="Gmail OAuth is not configured. No mailbox is read in this milestone.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="email-label-organize",
            name="Email Label / Organize Tool",
            description="Future email label/archive tool. No automatic archive, delete, or label changes.",
            category="email",
            status="disabled",
            riskLevel="high",
            autonomyLevel="approval_required",
            allowedAgents=["Mail Triage Agent", "Admin Task Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["email_organize"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=False,
            credentialRequired=True,
            configured=False,
            notes="Disabled until a provider and approval design are implemented.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="admin-task",
            name="Admin Task Tool",
            description="Creates local admin tasks and reminders in SQLite. No external side effects.",
            category="admin",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Admin Task Agent", "Follow-Up Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["task_creation"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=False,
            readOnly=False,
            writeEnabled=True,
            configured=True,
            notes="Local database task creation only.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="ecommerce-research",
            name="E-Commerce Research Tool",
            description="Local/model-assisted research planning for product and niche opportunities. No marketplace publishing or paid API use.",
            category="commerce",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["E-Commerce Product Trend Scout", "Niche Validation Agent", "AI Dropshipping Research Agent", "E-Commerce Critic Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["commerce_research", "classification"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Research/draft mode only. No live supplier, marketplace, or paid API calls.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="product-idea-generator",
            name="Product Idea Generator Tool",
            description="Generates local draft product concepts and niche angles for review.",
            category="commerce",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["E-Commerce Product Trend Scout", "Printify Product Concept Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["idea_generation", "drafting"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Local idea generation only.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="listing-draft",
            name="Listing Draft Tool",
            description="Creates local marketplace listing drafts. Publishing remains disabled.",
            category="commerce",
            status="available",
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Etsy Listing Draft Agent", "Shopify Store Planning Agent", "SEO Tags Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["listing_draft", "seo"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Draft-only. No Etsy, Shopify, or Printify publishing is connected.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="seo-tags",
            name="SEO Tags Tool",
            description="Creates draft marketplace tags and keywords.",
            category="commerce",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["SEO Tags Agent", "Etsy Listing Draft Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["seo", "keywords"],
            requiresApprovalForUse=False,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Draft-only keyword generation.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="pricing-estimate",
            name="Pricing Estimate Tool",
            description="Creates local pricing and margin estimates with explicit assumptions.",
            category="commerce",
            status="available",
            riskLevel="low",
            autonomyLevel="autonomous_safe",
            allowedAgents=["E-Commerce Pricing Agent", "E-Commerce Critic Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["pricing", "margin"],
            requiresApprovalForUse=False,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Estimate only. Confirm supplier costs, fees, taxes, shipping, and returns before launch.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="ip-trademark-risk",
            name="IP / Trademark Risk Heuristic Tool",
            description="Flags obvious protected-term risk in product/listing drafts. Not legal advice.",
            category="commerce",
            status="available",
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["IP / Trademark Risk Agent", "E-Commerce Critic Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["E-Commerce", "Command"],
            requiredCapabilities=["risk_review", "policy"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            draftOnly=True,
            configured=True,
            notes="Heuristic only. Legal review is still required before relying on IP/trademark conclusions.",
            createdAt=now,
            updatedAt=now,
        ),
        *_slack_tools(now),
        *_gmail_tools(now),
        *_draft_or_disabled_tools(now),
    ]


def _slack_tools(now: str) -> List[ToolDefinition]:
    slack_configured = bool(token_config()["bot_token"])
    slack_status = "connected" if slack_configured else "not_configured"
    common_agents = ["Alfonzo - Boss Agent", "Tool Access Agent", "Critic / Risk Agent", "QA/Test Agent", "Mail/Admin Agent"]
    common_divisions = ["Command", "Local Business", "Mail / Admin", "E-Commerce", "System"]
    return [
        ToolDefinition(
            id="slack-read",
            name="Slack Read Tool",
            description="Reads limited configured Slack channel history when Slack is configured and scopes allow it.",
            category="communications",
            status=slack_status,
            riskLevel="medium",
            autonomyLevel="manual_only",
            allowedAgents=common_agents,
            allowedDivisions=common_divisions,
            requiredCapabilities=["slack_read", "status_summary"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=True,
            credentialRequired=True,
            configured=slack_configured,
            notes="Reads are limited to mapped internal channels. No Slack tokens are stored in SQLite.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="slack-post",
            name="Slack Post Tool",
            description="Posts scoped internal agent status updates to mapped Slack channels.",
            category="communications",
            status=slack_status,
            riskLevel="medium",
            autonomyLevel="approval_required",
            allowedAgents=common_agents,
            allowedDivisions=common_divisions,
            requiredCapabilities=["slack_post", "agent_updates"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=True,
            externalFacing=True,
            credentialRequired=True,
            configured=slack_configured,
            notes="Internal workspace updates may be enabled per channel mapping. External/customer-impacting posts remain approval-gated.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="slack-approval",
            name="Slack Approval Tool",
            description="Posts approval cards to a mapped Slack approvals channel. Underlying action still requires Mission Control approval.",
            category="communications",
            status=slack_status,
            riskLevel="medium",
            autonomyLevel="approval_required",
            allowedAgents=["Alfonzo - Boss Agent", "Critic / Risk Agent", "Tool Access Agent"],
            allowedDivisions=["Command", "Local Business", "Mail / Admin", "E-Commerce"],
            requiredCapabilities=["approval_card", "slack_post"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=True,
            externalFacing=True,
            credentialRequired=True,
            configured=slack_configured,
            notes="Approval cards can mirror pending gates. Approval execution remains controlled by Mission Control.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="slack-kanban",
            name="Slack Kanban Tool",
            description="Creates local Kanban cards and optionally mirrors card summaries to mapped Slack channels.",
            category="workflow",
            status=slack_status,
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Alfonzo - Boss Agent", "QA/Test Agent", "Tool Access Agent", "Admin Task Agent"],
            allowedDivisions=common_divisions,
            requiredCapabilities=["kanban", "workflow_tracking"],
            requiresApprovalForUse=False,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=True,
            externalFacing=True,
            credentialRequired=True,
            configured=slack_configured,
            notes="Internal Kanban cards are always local; Slack sync requires configured mapping.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="slack-delete-admin",
            name="Slack Delete / Admin Tool",
            description="Slack message deletion, user invite, and workspace administration are disabled.",
            category="communications",
            status="disabled",
            riskLevel="critical",
            autonomyLevel="disabled",
            allowedAgents=[],
            allowedDivisions=[],
            requiredCapabilities=["slack_admin"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=False,
            destructive=True,
            externalFacing=True,
            credentialRequired=True,
            configured=False,
            notes="Disabled by guardrail. Mission Control does not delete Slack messages or alter workspace settings.",
            createdAt=now,
            updatedAt=now,
        ),
    ]


def _gmail_tools(now: str) -> List[ToolDefinition]:
    return [
        ToolDefinition(
            id="gmail-read",
            name="Gmail Read Tool",
            description="Reads limited recent Gmail messages only after OAuth is connected. No archive, delete, label, or forward action.",
            category="email",
            status="not_configured",
            riskLevel="medium",
            autonomyLevel="manual_only",
            allowedAgents=["Mail Triage Agent", "Inbox Summary Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["gmail_read", "summarization"],
            requiresApprovalForUse=False,
            readOnly=True,
            credentialRequired=True,
            configured=False,
            notes="OAuth required. Limited recent message read only.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="gmail-draft",
            name="Gmail Draft Tool",
            description="Creates Gmail drafts when OAuth is connected. No sending occurs.",
            category="email",
            status="not_configured",
            riskLevel="medium",
            autonomyLevel="autonomous_safe",
            allowedAgents=["Email Draft Agent", "Follow-Up Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["gmail_draft"],
            requiresApprovalForUse=False,
            readOnly=False,
            draftOnly=True,
            writeEnabled=True,
            credentialRequired=True,
            configured=False,
            notes="Draft creation only. Sending requires a separate approved gate.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="gmail-send",
            name="Gmail Send Tool",
            description="Sends an approved Gmail draft only after explicit approval. Never runs automatically.",
            category="email",
            status="disabled",
            riskLevel="critical",
            autonomyLevel="approval_required",
            allowedAgents=["Email Draft Agent", "Follow-Up Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["gmail_send"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            draftOnly=False,
            writeEnabled=True,
            externalFacing=True,
            credentialRequired=True,
            configured=False,
            notes="Blocked unless Gmail is connected and a send approval gate is approved.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="gmail-delete",
            name="Gmail Delete Tool",
            description="Disabled. Mission Control does not delete Gmail messages.",
            category="email",
            status="disabled",
            riskLevel="critical",
            autonomyLevel="disabled",
            allowedAgents=["Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["gmail_delete"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            destructive=True,
            externalFacing=True,
            credentialRequired=True,
            configured=False,
            notes="Not implemented. Email deletion remains blocked.",
            createdAt=now,
            updatedAt=now,
        ),
        ToolDefinition(
            id="gmail-archive-label",
            name="Gmail Archive / Label Tool",
            description="Disabled for this milestone. No automatic archive or label changes.",
            category="email",
            status="disabled",
            riskLevel="high",
            autonomyLevel="approval_required",
            allowedAgents=["Mail Triage Agent", "Admin Task Agent", "Alfonzo - Boss Agent"],
            allowedDivisions=["Mail / Admin", "Command"],
            requiredCapabilities=["gmail_organize"],
            requiresApprovalForUse=True,
            requiresApprovalForExternalAction=True,
            readOnly=False,
            writeEnabled=False,
            externalFacing=True,
            credentialRequired=True,
            configured=False,
            notes="Not implemented. Archive/label changes remain blocked.",
            createdAt=now,
            updatedAt=now,
        ),
    ]


def _draft_or_disabled_tools(now: str) -> List[ToolDefinition]:
    specs = [
        ("email-draft", "Email Draft Tool", "email", "available", "medium", "autonomous_safe", True, False),
        ("email-send", "Email Send Tool", "email", "disabled", "critical", "disabled", False, True),
        ("etsy-draft", "Etsy Draft Tool", "commerce", "not_configured", "high", "approval_required", True, False),
        ("shopify-draft", "Shopify Draft Tool", "commerce", "not_configured", "high", "approval_required", True, False),
        ("printify-draft", "Printify Draft Tool", "commerce", "not_configured", "high", "approval_required", True, False),
        ("social-media-draft", "Social Media Draft Tool", "publishing", "not_configured", "high", "approval_required", True, False),
        ("trading-watcher", "Trading Watcher Tool", "finance", "disabled", "critical", "disabled", True, True),
        ("browser-automation", "Browser Automation Tool", "automation", "disabled", "high", "approval_required", False, True),
    ]
    tools: List[ToolDefinition] = []
    for tool_id, name, category, status, risk, autonomy, draft_only, external in specs:
        tools.append(
            ToolDefinition(
                id=tool_id,
                name=name,
                description=f"{name} placeholder. Draft/watch modes only unless a future guarded integration is configured.",
                category=category,
                status=status,
                riskLevel=risk,
                autonomyLevel=autonomy,
                allowedAgents=["Alfonzo - Boss Agent", "E-Commerce Agent", "Etsy Listing Draft Agent", "Shopify Store Planning Agent", "Printify Product Concept Agent", "Outreach Draft Agent", "Email Draft Agent", "Mail Agent", "Automation Agent", "Finance Watcher Agent"],
                allowedDivisions=["Command", "E-Commerce", "Local Business", "Mail / Admin", "Content Creation", "Automation", "Finance Watcher"],
                requiredCapabilities=[category],
                requiresApprovalForUse=risk in {"high", "critical"},
                requiresApprovalForExternalAction=True,
                readOnly=True,
                draftOnly=draft_only,
                writeEnabled=False,
                destructive=False,
                externalFacing=external,
                paidAction=category in {"commerce", "finance"},
                credentialRequired=True,
                configured=tool_id == "email-draft",
                notes="Local drafts are available. No real external action is connected in this phase." if tool_id == "email-draft" else "No real external action is connected in this phase.",
                createdAt=now,
                updatedAt=now,
            )
        )
    return tools


def _default_permissions(now: str) -> Iterable[ToolPermission]:
    return [
        ToolPermission(id="perm-all-deterministic", toolId="deterministic-local-reasoning", agentName="*", division="*", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-all-database", toolId="local-database", agentName="*", division="*", canUse=True, canRead=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-command-ollama", toolId="ollama-local-model", agentName="Alfonzo - Boss Agent", division="Command", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-critic-ollama", toolId="ollama-local-model", agentName="Critic / Risk Agent", division="Command", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-market-rss", toolId="rss-news-fetch", agentName="Market Trends Agent", division="Market Intelligence", canUse=True, canRead=True, maxRiskAllowedWithoutApproval="low", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-website-audit-fetch", toolId="website-homepage-fetch", agentName="Website Audit Agent", division="Local Business", canUse=True, canRead=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-backup-export", toolId="backup-export", agentName="Alfonzo - Boss Agent", division="Command", canUse=True, canRead=True, requiresApproval=True, maxRiskAllowedWithoutApproval="low", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-outreach-draft", toolId="email-draft", agentName="Outreach Draft Agent", division="Local Business", canUse=True, canRead=True, canDraft=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-mail-read", toolId="email-read", agentName="Mail Triage Agent", division="Mail / Admin", canUse=True, canRead=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-inbox-summary-read", toolId="email-read", agentName="Inbox Summary Agent", division="Mail / Admin", canUse=True, canRead=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-email-draft", toolId="email-draft", agentName="Email Draft Agent", division="Mail / Admin", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-gmail-read-triage", toolId="gmail-read", agentName="Mail Triage Agent", division="Mail / Admin", canUse=True, canRead=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-gmail-read-summary", toolId="gmail-read", agentName="Inbox Summary Agent", division="Mail / Admin", canUse=True, canRead=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-gmail-draft", toolId="gmail-draft", agentName="Email Draft Agent", division="Mail / Admin", canUse=True, canRead=True, canDraft=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-gmail-send", toolId="gmail-send", agentName="Email Draft Agent", division="Mail / Admin", canUse=True, canRead=True, canExecute=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-admin-task", toolId="admin-task", agentName="Admin Task Agent", division="Mail / Admin", canUse=True, canRead=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-ecommerce-research", toolId="ecommerce-research", agentName="E-Commerce Product Trend Scout", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-niche-validation", toolId="ecommerce-research", agentName="Niche Validation Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-product-idea-trend-scout", toolId="product-idea-generator", agentName="E-Commerce Product Trend Scout", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-product-idea-generator", toolId="product-idea-generator", agentName="Printify Product Concept Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-listing-draft", toolId="listing-draft", agentName="Etsy Listing Draft Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-listing-seo-tags", toolId="seo-tags", agentName="Etsy Listing Draft Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-pricing-estimate", toolId="pricing-estimate", agentName="E-Commerce Pricing Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-seo-tags", toolId="seo-tags", agentName="SEO Tags Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-ip-risk", toolId="ip-trademark-risk", agentName="IP / Trademark Risk Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-commerce-critic-ip-risk", toolId="ip-trademark-risk", agentName="E-Commerce Critic Agent", division="E-Commerce", canUse=True, canRead=True, canDraft=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-read-alfonzo", toolId="slack-read", agentName="Alfonzo - Boss Agent", division="Command", canUse=True, canRead=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-post-alfonzo", toolId="slack-post", agentName="Alfonzo - Boss Agent", division="Command", canUse=True, canRead=True, canWrite=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-approval-critic", toolId="slack-approval", agentName="Critic / Risk Agent", division="Command", canUse=True, canRead=True, canWrite=True, requiresApproval=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-kanban-alfonzo", toolId="slack-kanban", agentName="Alfonzo - Boss Agent", division="Command", canUse=True, canRead=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-kanban-qa", toolId="slack-kanban", agentName="QA/Test Agent", division="Command", canUse=True, canRead=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
        ToolPermission(id="perm-slack-kanban-admin-task", toolId="slack-kanban", agentName="Admin Task Agent", division="Mail / Admin", canUse=True, canRead=True, canWrite=True, maxRiskAllowedWithoutApproval="medium", createdAt=now, updatedAt=now),
    ]


def _matching_permission(permissions: List[ToolPermission], tool_id: str, agent_name: str, division: str) -> ToolPermission | None:
    matches = [
        permission
        for permission in permissions
        if permission.toolId == tool_id and _permission_matches(permission, agent_name, division)
    ]
    return matches[0] if matches else None


def _permission_matches(permission: ToolPermission, agent_name: str, division: str) -> bool:
    return permission.agentName in {agent_name, "*"} and permission.division in {division, "*"}


def _evaluate_access(
    tool: ToolDefinition,
    permission: ToolPermission | None,
    request: ToolAccessCheckRequest,
) -> tuple[str, str]:
    if tool.status in {"disabled", "not_configured", "disconnected", "error"}:
        return "blocked", f"{tool.name} is {tool.status.replace('_', ' ')}."
    if not tool.configured and tool.status not in {"available", "connected"}:
        return "blocked", f"{tool.name} is not configured."
    if permission is None or not permission.canUse:
        return "blocked", f"{request.agentName} does not have permission to use {tool.name}."
    action = request.requestedAction.lower()
    if ("write" in action or "execute" in action) and not permission.canWrite and not permission.canExecute:
        if not tool.draftOnly:
            return "approval_required", f"{tool.name} write/execute action requires approval."
    risky = (
        tool.requiresApprovalForUse
        or permission.requiresApproval
        or tool.externalFacing
        or tool.paidAction
        or tool.destructive
        or RISK_ORDER[max_risk(tool.riskLevel, request.riskLevel)] > RISK_ORDER[permission.maxRiskAllowedWithoutApproval]
    )
    if risky:
        return "approval_required", f"{tool.name} is {tool.riskLevel} risk or external-facing; approval is required."
    return "allowed", f"{tool.name} can run safely for {request.agentName} in {request.division}."


def _save_decision(
    store: SQLiteStore,
    tool_id: str,
    tool_name: str,
    agent_name: str,
    requested_action: str,
    decision: str,
    reason: str,
    risk_level: RiskLevel,
    created_at: str,
) -> ToolAccessDecision:
    record = ToolAccessDecision(
        id=new_id(),
        toolId=tool_id,
        toolName=tool_name,
        agentName=agent_name,
        requestedAction=requested_action,
        decision=decision,
        reason=reason,
        riskLevel=risk_level,
        createdAt=created_at,
    )
    return store.save_tool_access_decision(record)


def _record_execution(
    store: SQLiteStore,
    request: ToolExecutionRequest,
    tool_name: str,
    status: str,
    output_preview: str,
    started_at: str,
    approval_gate_id: str | None = None,
    error: str | None = None,
) -> ToolExecutionRecord:
    completed_at = now_iso()
    record = ToolExecutionRecord(
        id=new_id(),
        toolId=request.toolId,
        toolName=tool_name,
        agentName=request.agentName,
        division=request.division,
        missionPlanId=request.missionPlanId,
        missionStepId=request.missionStepId,
        actionType=request.requestedAction,
        inputPreview=request.inputPreview[:500],
        outputPreview=output_preview[:500],
        status=status,
        riskLevel=request.riskLevel,
        approvalRequired=status == "approval_required",
        approvalGateId=approval_gate_id,
        error=error,
        startedAt=started_at,
        completedAt=completed_at,
        durationMs=0,
    )
    return store.save_tool_execution(record)


def _safe_output(tool_id: str, action: str) -> str:
    return f"{tool_id} accepted safe local action: {action}. No external side effect performed."


def _health_status(store: SQLiteStore | None, tool_id: str, fallback: str) -> str:
    if tool_id == "ollama-local-model":
        return "connected" if _ollama_available() else "disconnected"
    if tool_id in {"gmail-read", "gmail-draft", "gmail-send"} and store is not None:
        status = gmail_status(store).status
        if status == "connected":
            return "connected"
        if status == "needs_auth":
            return "not_configured"
        if status == "error":
            return "error"
        return "not_configured"
    if tool_id in {"slack-read", "slack-post", "slack-approval", "slack-kanban"}:
        return "connected" if token_config()["bot_token"] else "not_configured"
    return fallback


def _dynamic_configured(store: SQLiteStore, tool_id: str, fallback: bool) -> bool:
    if tool_id in {"gmail-read", "gmail-draft", "gmail-send"}:
        return gmail_status(store).status == "connected"
    if tool_id in {"slack-read", "slack-post", "slack-approval", "slack-kanban"}:
        return bool(token_config()["bot_token"])
    return fallback


def _dynamic_notes(store: SQLiteStore, tool_id: str, fallback: str) -> str:
    if tool_id in {"gmail-read", "gmail-draft", "gmail-send"}:
        status = gmail_status(store)
        if status.status == "connected":
            return "Gmail OAuth connected. Reads and drafts are available; sending requires an approved gate."
        if status.status == "needs_auth":
            return "Gmail credentials are configured. Complete OAuth before live reads or drafts."
        return "Gmail OAuth is not configured. Sample/manual Mail/Admin mode remains available."
    if tool_id in {"slack-read", "slack-post", "slack-approval", "slack-kanban"}:
        if token_config()["bot_token"]:
            return "Slack bot token detected. Use channel mappings to control where agent updates, approvals, and Kanban summaries can post."
        return "Slack is not configured. Set SLACK_BOT_TOKEN and map channels before posting or reading Slack."
    return fallback


def _ollama_available() -> bool:
    try:
        return OllamaClient().health().available
    except Exception:  # noqa: BLE001
        return False
