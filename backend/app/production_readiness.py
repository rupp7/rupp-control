from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .cost_governance import cost_summary
from .mail_provider import get_mail_provider_status
from .models import OperationsLiveSummary, ProductionReadinessStatus
from .openai_provider import openai_status
from .slack_provider import slack_status, socket_status
from .storage import SQLiteStore
from .utils import now_iso


def operations_live_summary(store: SQLiteStore) -> OperationsLiveSummary:
    run_state = store.get_autonomous_run_state()
    workflows = store.list_end_to_end_workflow_runs()
    agents = store.list_agent_workspaces()
    artifacts = store.list_agent_artifacts()
    approvals = store.list_approval_gates()
    boards = store.list_kanban_boards()
    cards = store.list_kanban_cards()
    tools = store.list_tool_definitions()
    slack = slack_status(store)
    gmail = get_mail_provider_status(store)
    openai = openai_status(store)
    budget = cost_summary(store)

    active_workflows = [
        _compact_workflow(run)
        for run in workflows
        if run.status in {"planned", "running", "paused_for_approval"}
    ][:8]
    active_agents = [
        {
            "agentName": agent.agentName,
            "division": agent.division,
            "status": agent.status,
            "currentTaskSummary": agent.currentTaskSummary,
            "lastActivityAt": agent.lastActivityAt,
        }
        for agent in agents
        if agent.status not in {"idle", "completed"}
    ][:12]
    pending_approvals = [
        {
            "id": gate.id,
            "requestedAction": gate.requestedAction,
            "requestingAgent": gate.requestingAgent,
            "division": gate.division,
            "riskLevel": gate.riskLevel,
            "createdAt": gate.createdAt,
        }
        for gate in approvals
        if gate.status == "pending"
    ][:10]
    warning_items: List[str] = []
    if slack.status == "not_configured":
        warning_items.append("Slack is not configured; agent event and approval mirroring remain local.")
    if gmail.status in {"not_configured", "needs_auth", "error"}:
        warning_items.append("Gmail is not connected; Mail/Admin provider mode is unavailable.")
    if openai.status in {"not_configured", "disabled", "error"}:
        warning_items.append("OpenAI is not ready; live model execution may use local or emergency fallback.")

    return OperationsLiveSummary(
        generatedAt=now_iso(),
        currentRunState=run_state.model_dump() if run_state else {"status": "idle"},
        activeWorkflows=active_workflows,
        activeAgents=active_agents,
        recentArtifacts=[
            {
                "id": artifact.id,
                "title": artifact.title,
                "agentName": artifact.agentName,
                "division": artifact.division,
                "artifactType": artifact.artifactType,
                "status": artifact.status,
                "createdAt": artifact.createdAt,
            }
            for artifact in artifacts[:8]
        ],
        pendingApprovals=pending_approvals,
        kanbanStatus={
            "boardCount": len(boards),
            "cardCount": len(cards),
            "blockedCards": len([card for card in cards if card.status == "blocked"]),
            "reviewCards": len([card for card in cards if card.status == "review"]),
        },
        slackSyncStatus={
            "status": slack.status,
            "enabledMappings": len([mapping for mapping in store.list_slack_channel_mappings() if mapping.enabled]),
            "socketMode": socket_status().status,
            "recentFailures": len([message for message in store.list_slack_message_records() if message.status == "failed"]),
        },
        gmailStatus={"status": gmail.status, "provider": gmail.provider, "connected": gmail.status == "connected"},
        openAIStatus={"status": openai.status, "enabled": openai.enabled, "selectedModel": openai.alfonzoModel},
        budgetStatus={
            "dailyUsageUsd": budget.dailyEstimatedUsd,
            "monthlyUsageUsd": budget.monthlyEstimatedUsd,
            "dailyBudgetUsd": budget.dailyBudgetUsd,
            "monthlyBudgetUsd": budget.monthlyBudgetUsd,
            "status": "warning" if budget.warnings else "ok",
        },
        toolReadinessHighlights={
            "totalTools": len(tools),
            "available": len([tool for tool in tools if tool.status in {"available", "connected"}]),
            "blockedOrDisabled": len([tool for tool in tools if tool.status in {"disabled", "not_configured", "error"}]),
        },
        warnings=warning_items,
        recommendedOperatorActions=_operator_actions(slack.status, gmail.status, openai.status, len(pending_approvals)),
    )


def production_readiness_status(store: SQLiteStore) -> ProductionReadinessStatus:
    database = store.get_database_status()
    live_settings = store.get_live_operations_settings()
    openai = openai_status(store)
    gmail = get_mail_provider_status(store)
    slack = slack_status(store)
    budget = cost_summary(store)
    approvals_ready = True
    secrets_safe = True
    runtime_paths_ignored = _gitignore_covers_runtime_paths()

    blockers: List[str] = []
    warnings: List[str] = []
    if database.warnings or database.pendingMigrations:
        blockers.append("Resolve database warnings or pending migrations before hosting.")
    if openai.status in {"not_configured", "disabled", "error"}:
        warnings.append("OpenAI is not fully configured for live model execution.")
    if slack.status not in {"configured", "connected"}:
        warnings.append("Slack is not configured; production coordination is local-only.")
    if gmail.status not in {"connected", "needs_auth"}:
        warnings.append("Gmail provider is not connected; Mail/Admin real data mode is limited.")
    if not runtime_paths_ignored:
        blockers.append("Confirm local runtime database/token paths are ignored before pushing to GitHub.")
    if budget.warnings:
        warnings.extend(budget.warnings)

    next_steps = [
        "Run the smoke test before every GitHub push.",
        "Map Slack channels and send a test message before enabling Slack mirroring.",
        "Back up SQLite before any schema migration or deployment experiment.",
    ]
    if slack.status == "not_configured":
        next_steps.insert(1, "Set SLACK_BOT_TOKEN and map existing Slack channels.")
    if openai.status == "not_configured":
        next_steps.insert(1, "Set OPENAI_API_KEY through the approved environment/keychain path.")

    return ProductionReadinessStatus(
        generatedAt=now_iso(),
        backendHealthy=True,
        databaseHealthy=not database.warnings,
        migrationsCurrent=database.schemaVersion == store.schema_version,
        openAIConfigured=openai.status not in {"not_configured", "disabled"},
        costGovernanceConfigured=budget.dailyBudgetUsd is not None and budget.monthlyBudgetUsd is not None,
        gmailConfigured=gmail.status in {"connected", "needs_auth"},
        slackConfigured=slack.status in {"configured", "connected"},
        approvalConsoleReady=approvals_ready,
        liveOperationsMode=live_settings.mode if live_settings else "guided_live",
        secretsSafe=secrets_safe,
        localRuntimePathsIgnored=runtime_paths_ignored,
        unresolvedCriticalWarnings=warnings,
        deploymentBlockers=blockers,
        recommendedNextSteps=next_steps,
    )


def _compact_workflow(run: Any) -> Dict[str, Any]:
    return {
        "id": run.id,
        "name": run.name,
        "division": run.division,
        "status": run.status,
        "artifactsCreated": run.artifactsCreated,
        "approvalsCreated": run.approvalsCreated,
        "startedAt": run.startedAt,
    }


def _operator_actions(slack_status_value: str, gmail_status_value: str, openai_status_value: str, pending_count: int) -> List[str]:
    actions: List[str] = []
    if pending_count:
        actions.append(f"Review {pending_count} pending approval request(s).")
    if slack_status_value == "not_configured":
        actions.append("Configure Slack and channel mappings to mirror agent work.")
    if gmail_status_value in {"not_configured", "needs_auth"}:
        actions.append("Connect Gmail before enabling real Mail/Admin review routines.")
    if openai_status_value in {"not_configured", "disabled", "error"}:
        actions.append("Verify OpenAI live pilot setup and cost budgets.")
    return actions or ["System is ready for local safe-mode operation."]


def _gitignore_covers_runtime_paths() -> bool:
    try:
        repo_root = Path(__file__).resolve().parents[2]
        text = (repo_root / ".gitignore").read_text(encoding="utf-8")
    except OSError:
        return False
    required_terms = ["backend/data/*.db", "backend/data/*.sqlite", ".env"]
    return all(term in text for term in required_terms)
