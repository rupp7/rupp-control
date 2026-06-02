from __future__ import annotations

from .agent_executor import execute_agent
from .ecommerce import run_ecommerce_opportunity_scan
from .execution_intelligence import get_execution_status
from .florida_intelligence import run_florida_business_scan
from .learning import generate_learning_insights
from .mail_admin import run_mail_admin_review
from .mail_provider import get_mail_provider_status
from .market_trends import run_market_trends_research
from .models import (
    AdminTask,
    AgentExecutionRequest,
    ApprovalGate,
    AutonomousRoutine,
    AutonomousRoutinePatch,
    AutonomousRunCycle,
    AutonomousRunState,
    EcommerceOpportunityScanRequest,
    FloridaBusinessScanRequest,
    MailAdminReviewRequest,
    MissionCreate,
    ToolExecutionRequest,
)
from .openai_provider import ensure_openai_settings, openai_status
from .storage import SQLiteStore
from .tools import ensure_tool_defaults, execute_tool
from .utils import new_id, now_iso


def ensure_autonomous_defaults(store: SQLiteStore) -> None:
    if store.get_autonomous_run_state() is None:
        store.save_autonomous_run_state(AutonomousRunState())
    existing = {routine.id: routine for routine in store.list_autonomous_routines()}
    for routine in _default_routines():
        current = existing.get(routine.id)
        if current is None:
            store.save_autonomous_routine(routine)
        else:
            store.save_autonomous_routine(
                current.model_copy(
                    update={
                        "name": routine.name,
                        "description": routine.description,
                        "division": routine.division,
                        "priority": routine.priority,
                        "cadence": routine.cadence,
                        "safeToAutoRun": routine.safeToAutoRun,
                        "requiresApproval": routine.requiresApproval,
                        "requiredTools": routine.requiredTools,
                        "assignedAgents": routine.assignedAgents,
                    }
                )
            )
    ensure_openai_settings(store)


def get_run_state(store: SQLiteStore) -> AutonomousRunState:
    ensure_autonomous_defaults(store)
    return store.get_autonomous_run_state() or AutonomousRunState()


def list_cycles(store: SQLiteStore) -> list[AutonomousRunCycle]:
    ensure_autonomous_defaults(store)
    return store.list_autonomous_cycles()


def list_routines(store: SQLiteStore) -> list[AutonomousRoutine]:
    ensure_autonomous_defaults(store)
    return store.list_autonomous_routines()


def patch_routine(store: SQLiteStore, routine_id: str, patch: AutonomousRoutinePatch) -> AutonomousRoutine | None:
    ensure_autonomous_defaults(store)
    return store.update_autonomous_routine(routine_id, patch)


def run_autonomous_cycle(store: SQLiteStore) -> AutonomousRunCycle:
    ensure_autonomous_defaults(store)
    ensure_tool_defaults(store)
    now = now_iso()
    previous_cycles = store.list_autonomous_cycles()
    cycle = AutonomousRunCycle(
        id=new_id(),
        cycleNumber=len(previous_cycles) + 1,
        status="running",
        startedAt=now,
        triggerType="manual_run",
    )
    store.save_autonomous_run_state(
        AutonomousRunState(
            status="running",
            mode="safe_autonomous",
            startedAt=now,
            lastCycleAt=now,
            activeCycleId=cycle.id,
            summary="Alfonzo is running safe autonomous routines.",
        )
    )
    store.save_autonomous_cycle(cycle)

    missions_created: list[str] = []
    approvals_created: list[str] = []
    findings: list[str] = []
    next_actions: list[str] = []
    selected_divisions: set[str] = set()
    steps_run = 0

    try:
        _preflight(store, findings)
        for routine in sorted(store.list_autonomous_routines(), key=lambda item: _priority_sort(item.priority)):
            if not routine.enabled:
                continue
            selected_divisions.add(routine.division)
            if routine.requiresApproval or not routine.safeToAutoRun:
                gate = _create_routine_gate(store, routine)
                approvals_created.append(gate.id)
                findings.append(f"{routine.name} paused for approval: {gate.reason}")
                continue
            tool_check = _check_routine_tools(store, routine)
            if tool_check["status"] == "approval_required":
                approvals_created.extend(tool_check["approvalGateIds"])
                findings.append(f"{routine.name} paused for tool approval: {tool_check['reason']}")
                continue
            if tool_check["status"] == "blocked":
                findings.append(f"{routine.name} skipped because a required tool is unavailable: {tool_check['reason']}")
                continue
            mission = store.create_mission(
                MissionCreate(
                    title=f"Autonomous routine: {routine.name}",
                    description=f"Alfonzo selected this safe routine during autonomous run cycle {cycle.cycleNumber}. {routine.description}",
                    priority=routine.priority,
                    assignedAgentId=_agent_id(routine.assignedAgents[0] if routine.assignedAgents else "Alfonzo - Boss Agent"),
                    category=_mission_category(routine.division),
                    requiresApproval=False,
                )
            )
            missions_created.append(mission.id)
            findings.append(_run_routine(store, routine, cycle.cycleNumber))
            routine.lastRunAt = now_iso()
            store.save_autonomous_routine(routine)
            steps_run += 1

        if approvals_created:
            next_actions.append("Review pending approval gates before external, admin, or codebase actions.")
        next_actions.append("Review the latest run findings, then let Alfonzo run another safe cycle when ready.")
        learning_summary = _learning_summary(store)
        system_summary = "Codebase improvement remains suggestion-only. No files were edited, committed, deleted, or published."
        status = "paused_for_approval" if approvals_created else "completed"
        completed = now_iso()
        cycle = cycle.model_copy(
            update={
                "status": status,
                "completedAt": completed,
                "selectedDivisions": sorted(selected_divisions),
                "missionsCreated": missions_created,
                "stepsRun": steps_run,
                "approvalsCreated": approvals_created,
                "findingsSummary": "\n".join(findings[-12:]),
                "nextRecommendedActions": next_actions,
                "learningSummary": learning_summary,
                "systemImprovementSummary": system_summary,
            }
        )
        store.save_autonomous_cycle(cycle)
        store.save_autonomous_run_state(
            AutonomousRunState(
                status="paused" if approvals_created else "idle",
                mode="safe_autonomous",
                startedAt=now,
                lastCycleAt=completed,
                activeCycleId=cycle.id,
                summary=cycle.findingsSummary,
            )
        )
        return cycle
    except Exception as error:
        failed = cycle.model_copy(update={"status": "failed", "completedAt": now_iso(), "error": str(error)})
        store.save_autonomous_cycle(failed)
        store.save_autonomous_run_state(
            AutonomousRunState(
                status="error",
                mode="safe_autonomous",
                startedAt=now,
                stoppedAt=now_iso(),
                activeCycleId=cycle.id,
                summary="Autonomous run failed.",
                error=str(error),
            )
        )
        raise


def pause_run(store: SQLiteStore) -> AutonomousRunState:
    state = get_run_state(store)
    return store.save_autonomous_run_state(state.model_copy(update={"status": "paused", "summary": "Autonomous mode paused by user."}))


def stop_run(store: SQLiteStore) -> AutonomousRunState:
    state = get_run_state(store)
    return store.save_autonomous_run_state(
        state.model_copy(update={"status": "stopped", "stoppedAt": now_iso(), "summary": "Autonomous mode stopped by user."})
    )


def resume_run(store: SQLiteStore) -> AutonomousRunState:
    state = get_run_state(store)
    return store.save_autonomous_run_state(state.model_copy(update={"status": "running", "summary": "Autonomous mode resumed."}))


def _preflight(store: SQLiteStore, findings: list[str]) -> None:
    db_status = store.get_database_status()
    integrity = store.run_integrity_check()
    execution = get_execution_status(store)
    openai = openai_status(store)
    pending = [gate for gate in store.list_approval_gates() if gate.status == "pending"]
    findings.extend(
        [
            f"Preflight: database schema v{db_status.schemaVersion}, {len(db_status.warnings)} database warning(s).",
            f"Integrity check: {integrity.summaryStatus}.",
            f"Execution mode: {execution.currentMode}; Ollama connected: {execution.ollamaConnected}.",
            f"OpenAI provider: {openai.status}; enabled: {openai.enabled}; key present: {openai.apiKeyPresent}.",
            f"Pending approvals: {len(pending)}.",
        ]
    )


def _check_routine_tools(store: SQLiteStore, routine: AutonomousRoutine) -> dict:
    approval_gate_ids: list[str] = []
    for tool_id in routine.requiredTools:
        execution = execute_tool(
            store,
            ToolExecutionRequest(
                toolId=tool_id,
                agentName=routine.assignedAgents[0] if routine.assignedAgents else "Alfonzo - Boss Agent",
                division=routine.division,
                requestedAction=f"autonomous_routine:{routine.id}",
                riskLevel="low",
                inputPreview=routine.description,
            ),
        )
        if execution.approvalGateId:
            approval_gate_ids.append(execution.approvalGateId)
        if execution.status == "approval_required":
            return {"status": "approval_required", "approvalGateIds": approval_gate_ids, "reason": execution.outputPreview}
        if execution.status in {"blocked", "failed"}:
            return {"status": "blocked", "approvalGateIds": approval_gate_ids, "reason": execution.error or execution.outputPreview}
    return {"status": "allowed", "approvalGateIds": approval_gate_ids, "reason": "Routine tools are available."}


def _run_routine(store: SQLiteStore, routine: AutonomousRoutine, cycle_number: int) -> str:
    if routine.id == "market-trend-scan":
        run = run_market_trends_research(store, "autonomous local business and marketing trends")
        return f"Market Trends Agent completed research run {run.id} with {len(run.opportunityIds)} opportunity signal(s)."
    if routine.id == "florida-opportunity-scan":
        workflow = run_florida_business_scan(store, FloridaBusinessScanRequest(city="all", maxLeads=6, mode="placeholder"))
        return f"Florida Local Business Scout completed workflow {workflow.id} and created {len(workflow.createdLeadIds)} lead candidate(s)."
    if routine.id == "mail-admin-review":
        provider = get_mail_provider_status(store)
        mode = "provider" if provider.status == "connected" else "sample"
        run = run_mail_admin_review(store, MailAdminReviewRequest(mode=mode, maxMessages=5))
        return f"Mail/Admin Review completed workflow {run.id}: {run.summary}"
    if routine.id == "ecommerce-opportunity-scan":
        run = run_ecommerce_opportunity_scan(store, EcommerceOpportunityScanRequest(goal="Autonomous draft-only e-commerce opportunity scan", maxIdeas=4, mode="placeholder"))
        return f"E-Commerce Opportunity Scan completed workflow {run.id}: {run.summary}"
    if routine.id == "learning-insight-review":
        insights = generate_learning_insights(store)
        return f"Learning Memory Agent generated {len(insights)} practical insight(s)."
    if routine.id == "pending-approval-review":
        pending = [gate for gate in store.list_approval_gates() if gate.status == "pending"]
        _execute_summary(store, routine, f"Summarize {len(pending)} pending approval gates for autonomous cycle {cycle_number}.")
        return f"Critic / Risk Agent reviewed {len(pending)} pending approval gate(s)."
    if routine.id == "tool-access-review":
        tools = store.list_tool_definitions()
        blocked = [tool for tool in tools if tool.status in {"disabled", "not_configured", "error"}]
        _execute_summary(store, routine, f"Review tool registry status: {len(tools)} tools, {len(blocked)} blocked or not configured.")
        return f"Tool Access Review checked {len(tools)} tool(s); {len(blocked)} are disabled, blocked, or not configured."
    if routine.id == "database-backup-reminder":
        task = AdminTask(
            id=new_id(),
            title="Review backup/export status",
            description="Reminder-only autonomous task. User may create a backup from System Data; no destructive action ran.",
            category="system_data",
            status="draft",
            assignedAgent="Alfonzo - Boss Agent",
            approvalRequired=False,
            createdAt=now_iso(),
            updatedAt=now_iso(),
        )
        store.save_admin_task(task)
        return "Database backup reminder created as a local admin task. No backup or reset was triggered automatically."
    _execute_summary(store, routine, routine.description)
    return f"{routine.name} completed with safe local summary mode."


def _execute_summary(store: SQLiteStore, routine: AutonomousRoutine, prompt: str) -> None:
    agent = routine.assignedAgents[0] if routine.assignedAgents else "Alfonzo - Boss Agent"
    execute_agent(
        store,
        AgentExecutionRequest(
            agentName=agent,
            division=routine.division,
            taskType="autonomous_routine_review",
            prompt=prompt,
            riskLevel="low",
            requiredCapabilities=["summarization"],
            context={"routineId": routine.id},
        ),
    )


def _create_routine_gate(store: SQLiteStore, routine: AutonomousRoutine) -> ApprovalGate:
    gate = ApprovalGate(
        id=new_id(),
        missionPlanId="autonomous-run",
        approvalType="autonomous_routine",
        reason=f"{routine.name} is disabled, external-facing, admin-level, or not safe to run automatically.",
        requestedAction=f"Approve running routine: {routine.name}",
        status="pending",
        createdAt=now_iso(),
    )
    return store.save_approval_gate(gate)


def _learning_summary(store: SQLiteStore) -> str:
    insights = store.list_learning_insights()[:3]
    if not insights:
        return "No strong stored learning signal yet. Keep submitting feedback and outcomes."
    return "Recent learning signals: " + "; ".join(insight.title for insight in insights)


def _priority_sort(priority: str) -> int:
    return {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(priority, 4)


def _agent_id(agent_name: str) -> str:
    return agent_name.lower().replace(" — ", "-").replace(" - ", "-").replace(" ", "-").replace("/", "-")


def _mission_category(division: str) -> str:
    if division in {"Local Business", "Market Intelligence"}:
        return "local_business" if division == "Local Business" else "research"
    if division == "Builder / Coding":
        return "coding"
    if division == "E-Commerce":
        return "ecommerce"
    return "planning"


def _default_routines() -> list[AutonomousRoutine]:
    now = now_iso()
    return [
        AutonomousRoutine(id="system-health-review", name="System Health Review", description="Check backend, database, execution mode, provider health, and integrity warnings.", division="System", enabled=True, priority="critical", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database"], assignedAgents=["Alfonzo - Boss Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="tool-access-review", name="Tool Access Review", description="Review tool registry state, blocked tools, and safe-use capability.", division="Tools & Access", enabled=True, priority="high", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database"], assignedAgents=["Critic / Risk Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="learning-insight-review", name="Learning Insight Review", description="Generate or refresh practical learning insights from feedback, outcomes, and performance records.", division="Memory / Learning", enabled=True, priority="high", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database"], assignedAgents=["Memory Learning Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="market-trend-scan", name="Market Trend Scan", description="Run safe market trend research and classify opportunity categories.", division="Market Intelligence", enabled=True, priority="high", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["rss-news-fetch", "local-database"], assignedAgents=["Market Trends Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="florida-opportunity-scan", name="Florida Opportunity Scan", description="Create placeholder/research-only Florida business opportunities for Boss Agent review.", division="Local Business", enabled=True, priority="high", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database", "deterministic-local-reasoning"], assignedAgents=["Florida Local Business Scout"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="local-business-service-pipeline", name="Local Business Service Pipeline", description="Manual end-to-end lead, offer, service asset, QA, risk review, outreach draft, approval, and learning workflow. No contact occurs.", division="Local Business", enabled=False, priority="high", cadence="manual", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database", "deterministic-local-reasoning", "email-draft"], assignedAgents=["Alfonzo - Boss Agent", "Service Asset Builder Agent", "QA/Test Agent", "Email Draft Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="pending-approval-review", name="Pending Approval Review", description="Summarize approvals waiting for user decision; do not execute them.", division="Command", enabled=True, priority="medium", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database"], assignedAgents=["Critic / Risk Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="database-backup-reminder", name="Database Backup Reminder", description="Create a local reminder to export or back up data; do not reset or export automatically.", division="System", enabled=True, priority="low", cadence="each_run", safeToAutoRun=True, requiresApproval=False, requiredTools=["local-database"], assignedAgents=["Alfonzo - Boss Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="codebase-improvement-review", name="Codebase Improvement Review", description="Suggestion-only review for future code improvements. File edits require approval.", division="Builder / Coding", enabled=False, priority="medium", cadence="manual", safeToAutoRun=False, requiresApproval=True, requiredTools=["codex-cli"], assignedAgents=["Builder Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="email-draft-routine", name="Email Draft Routine", description="Future mail draft workflow. Sending remains disabled.", division="Automation", enabled=False, priority="medium", cadence="manual", safeToAutoRun=False, requiresApproval=True, requiredTools=["email-draft", "email-send"], assignedAgents=["Mail Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="mail-admin-review", name="Mail/Admin Review", description="Draft-first inbox/admin review. Sample/manual mode is safe; provider mode requires mail configuration. Sending remains approval-gated.", division="Mail / Admin", enabled=False, priority="medium", cadence="manual", safeToAutoRun=True, requiresApproval=False, requiredTools=["email-draft", "admin-task", "local-database"], assignedAgents=["Mail Triage Agent", "Email Draft Agent", "Admin Task Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="ecommerce-opportunity-scan", name="E-Commerce Opportunity Scan", description="Draft/research product idea, listing, pricing, SEO, and IP-risk workflow. Publishing, orders, samples, ads, and paid APIs remain blocked.", division="E-Commerce", enabled=False, priority="medium", cadence="manual", safeToAutoRun=True, requiresApproval=False, requiredTools=["ecommerce-research", "product-idea-generator", "listing-draft", "pricing-estimate", "seo-tags", "ip-trademark-risk"], assignedAgents=["E-Commerce Product Trend Scout", "Niche Validation Agent", "E-Commerce Critic Agent"], lastRunAt=None, nextRunAt=None),
        AutonomousRoutine(id="content-creation-routine", name="Content Creation Routine", description="Future content draft workflow. Publishing remains disabled.", division="Content Creation", enabled=False, priority="medium", cadence="manual", safeToAutoRun=False, requiresApproval=True, requiredTools=["social-media-draft"], assignedAgents=["Content Strategy Agent"], lastRunAt=None, nextRunAt=None),
    ]
    FloridaBusinessScanRequest,
