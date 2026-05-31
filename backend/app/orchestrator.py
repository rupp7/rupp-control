from __future__ import annotations

import json
from typing import Callable, List

from .agent_executor import execute_agent
from .florida_intelligence import FloridaBusinessScanRequest, run_florida_business_scan, summarize_lessons
from .market_trends import run_market_trends_research
from .models import (
    AgentExecutionRequest,
    AgentTask,
    ApprovalGate,
    MissionPlan,
    MissionPlanDetail,
    MissionStep,
    ModelRouteRequest,
    OrchestratorPlanRequest,
    OrchestratorRun,
    ToolExecutionRequest,
)
from .runtime import ensure_runtime_defaults, route_model
from .storage import SQLiteStore
from .tools import ensure_tool_defaults, execute_tool
from .utils import make_log, new_id, now_iso


def create_mission_plan(store: SQLiteStore, payload: OrchestratorPlanRequest) -> MissionPlanDetail:
    ensure_runtime_defaults(store)
    ensure_tool_defaults(store)
    now = now_iso()
    goal = payload.goal.strip()
    is_florida_business_goal = _is_florida_business_goal(goal)
    plan = MissionPlan(
        id=new_id(),
        title="Florida Business Opportunity Operation" if is_florida_business_goal else "General Mission Operation",
        originalGoal=goal,
        createdBy="Alfonzo",
        status="planned",
        priority="high" if is_florida_business_goal else "medium",
        riskLevel="medium",
        approvalRequired=False,
        createdAt=now,
        updatedAt=now,
    )
    store.save_mission_plan(plan)
    planning_execution = execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Alfonzo - Boss Agent",
            division="Command",
            taskType="mission_planning",
            prompt=(
                "Build a supervised mission plan for this goal. State objective, likely agents, and approval gates.\n"
                f"Goal: {goal}"
            ),
            missionPlanId=plan.id,
            riskLevel=plan.riskLevel,
            requiredCapabilities=["planning", "delegation"],
            context={"goal": goal, "planTitle": plan.title},
        ),
    )
    steps = _florida_business_steps(plan.id, now) if is_florida_business_goal else _general_steps(plan.id, goal, now)
    routed_steps = []
    for step in steps:
        route = route_model(
            store,
            ModelRouteRequest(
                agentName=step.assignedAgent,
                taskType=step.title,
                riskLevel=step.riskLevel,
                costSensitivity="high" if step.division in {"Local Business", "Market Intelligence", "Memory / Learning"} else "medium",
                requiredCapabilities=[],
            ),
        )
        step = step.model_copy(
            update={
                "requiredTools": step.requiredTools or _required_tools_for_step(step),
                "selectedProvider": route.selectedProvider,
                "selectedModel": route.selectedModel,
                "executionMode": route.executionMode,
                "fallbackUsed": route.fallbackUsed,
                "routeReason": route.reason,
                "settingInfluence": route.settingInfluence,
                "timeoutSeconds": route.timeoutSeconds,
                "input": {
                    **step.input,
                    "planningExecutionId": planning_execution.id,
                    "planningPreview": planning_execution.output.get("preview"),
                },
            }
        )
        store.save_mission_step(step)
        routed_steps.append(step)
    return MissionPlanDetail(**plan.model_dump(), steps=routed_steps)


def run_mission_plan(store: SQLiteStore, mission_plan_id: str) -> OrchestratorRun:
    plan = store.get_mission_plan(mission_plan_id)
    if plan is None:
        raise ValueError(f"Mission plan not found: {mission_plan_id}")

    ensure_tool_defaults(store)
    started_at = now_iso()
    logs = [make_log(f"Alfonzo - Boss Agent started orchestrator run for '{plan.title}'.")]
    plan = plan.model_copy(update={"status": "running", "updatedAt": started_at})
    store.save_mission_plan(plan)

    steps = store.list_mission_steps(plan.id)
    context: dict = {}
    run_status = "completed"
    execution_counts = {"real_model": 0, "deterministic_fallback": 0, "placeholder": 0, "failed": 0, "paused": 0}
    tool_counts = {"used": 0, "blocked": 0, "approval_required": 0}

    for step in steps:
        if step.approvalRequired or step.riskLevel in {"high", "critical"}:
            gate = _create_approval_gate(store, plan, step)
            step = _update_step(store, step, status="awaiting_approval", output={"approvalGateId": gate.id})
            logs.append(make_log(f"Approval gate created for step {step.stepNumber}: {step.title}.", "warning"))
            execution_counts["paused"] += 1
            run_status = "paused_for_approval"
            break

        if not _dependencies_completed(store, step):
            step = _update_step(store, step, status="blocked", error="Dependency not completed.")
            logs.append(make_log(f"Step {step.stepNumber} blocked because dependencies are incomplete.", "warning"))
            run_status = "failed"
            break

        tool_result = _check_and_record_step_tools(store, plan.id, step)
        if tool_result["status"] == "approval_required":
            step = _update_step(
                store,
                step,
                status="awaiting_approval",
                toolAccessStatus="approval_required",
                toolExecutionIds=tool_result["executionIds"],
                approvalGateId=tool_result.get("approvalGateId"),
                blockedReason=tool_result["reason"],
                output={"toolAccess": tool_result},
            )
            logs.append(make_log(f"Step {step.stepNumber} paused by tool approval: {tool_result['reason']}", "warning"))
            tool_counts["approval_required"] += 1
            execution_counts["paused"] += 1
            run_status = "paused_for_approval"
            break
        if tool_result["status"] == "blocked":
            step = _update_step(
                store,
                step,
                status="blocked",
                toolAccessStatus="blocked",
                toolExecutionIds=tool_result["executionIds"],
                blockedReason=tool_result["reason"],
                error=tool_result["reason"],
            )
            logs.append(make_log(f"Step {step.stepNumber} blocked by tool access: {tool_result['reason']}", "warning"))
            tool_counts["blocked"] += 1
            run_status = "failed"
            break
        tool_counts["used"] += len(tool_result["executionIds"])

        route = route_model(
            store,
            ModelRouteRequest(
                agentName=step.assignedAgent,
                taskType=step.title,
                riskLevel=step.riskLevel,
                costSensitivity="high" if step.division in {"Local Business", "Market Intelligence", "Memory / Learning"} else "medium",
                requiredCapabilities=[],
            ),
        )
        step = _update_step(
            store,
            step,
            selectedProvider=route.selectedProvider,
            selectedModel=route.selectedModel,
            executionMode=route.executionMode,
            fallbackUsed=route.fallbackUsed,
            routeReason=route.reason,
        )
        logs.append(
            make_log(
                f"Step {step.stepNumber} assigned to {step.assignedAgent} in {step.division}: {step.title}. "
                f"Route: {route.selectedProvider}/{route.selectedModel} ({route.executionMode.replace('_', ' ')})."
            )
        )
        step = _update_step(store, step, status="running")
        logs.append(make_log(f"Step {step.stepNumber} started."))
        task = _create_task(store, plan.id, step, "safe_auto_step")

        try:
            artifacts = _run_step_artifacts(store, step, context)
            execution = execute_agent(
                store,
                AgentExecutionRequest(
                    agentName=step.assignedAgent,
                    division=step.division,
                    taskType=step.title,
                    prompt=_build_step_prompt(step, artifacts, context),
                    missionPlanId=plan.id,
                    missionStepId=step.id,
                    riskLevel=step.riskLevel,
                    requiredCapabilities=[],
                    context=artifacts,
                ),
            )
            output = {
                "artifacts": artifacts,
                "toolAccess": tool_result,
                "executionResultId": execution.id,
                "executionText": execution.output.get("text"),
                "executionPreview": execution.output.get("preview"),
                "executionMode": execution.executionMode,
                "selectedProvider": execution.selectedProvider,
                "selectedModel": execution.selectedModel,
                "fallbackUsed": execution.fallbackUsed,
                "fallbackReason": execution.fallbackReason,
                "routeReason": execution.routeReason,
                "settingInfluence": execution.settingInfluence,
                "durationMs": execution.durationMs,
                "timeoutSeconds": execution.timeoutSeconds,
                "status": execution.status,
            }
            context[step.title] = output
            task = task.model_copy(
                update={
                    "status": "completed",
                    "output": output,
                    "selectedProvider": execution.selectedProvider,
                    "selectedModel": execution.selectedModel,
                    "executionMode": execution.executionMode,
                    "executionResultId": execution.id,
                    "updatedAt": now_iso(),
                }
            )
            store.save_agent_task(task)
            if execution.executionMode in execution_counts:
                execution_counts[execution.executionMode] += 1
            step = _update_step(
                store,
                step,
                status="completed",
                output=output,
                executionMode=execution.executionMode,
                fallbackUsed=execution.fallbackUsed,
                fallbackReason=execution.fallbackReason,
                executionResultId=execution.id,
                selectedProvider=execution.selectedProvider,
                selectedModel=execution.selectedModel,
                routeReason=execution.routeReason,
                settingInfluence=execution.settingInfluence,
                durationMs=execution.durationMs,
                timeoutSeconds=execution.timeoutSeconds,
                toolAccessStatus="allowed",
                toolExecutionIds=tool_result["executionIds"],
                error=execution.error,
            )
            logs.append(
                make_log(
                    f"Step {step.stepNumber} completed: {step.title}. "
                    f"Execution: {execution.executionMode.replace('_', ' ')} via {execution.selectedProvider}/{execution.selectedModel}. "
                    f"Duration: {execution.durationMs or 0}ms.",
                    "warning" if execution.status == "fallback_completed" else "success",
                )
            )
        except Exception as error:  # noqa: BLE001 - returned into local run history
            task = task.model_copy(update={"status": "failed", "output": {"error": str(error)}, "updatedAt": now_iso()})
            store.save_agent_task(task)
            step = _update_step(store, step, status="failed", error=str(error))
            execution_counts["failed"] += 1
            logs.append(make_log(f"Step {step.stepNumber} failed: {error}", "danger"))
            run_status = "failed"
            break

    completed_at = now_iso()
    summary = _boss_summary(store, plan.id, run_status)
    summary = (
        f"{summary} Runtime: {execution_counts['real_model']} real-model step(s), "
        f"{execution_counts['deterministic_fallback']} fallback step(s), "
        f"{execution_counts['failed']} failed, {execution_counts['paused']} approval-paused. "
        f"Tools: {tool_counts['used']} used, {tool_counts['blocked']} blocked, "
        f"{tool_counts['approval_required']} approval-required."
    )
    logs.append(make_log(summary, "warning" if run_status == "paused_for_approval" else "success"))
    run = OrchestratorRun(
        id=new_id(),
        missionPlanId=plan.id,
        status=run_status,
        startedAt=started_at,
        completedAt=completed_at,
        summary=summary,
        logs=logs,
    )
    store.save_orchestrator_run(run)
    plan = plan.model_copy(update={"status": run_status, "updatedAt": completed_at})
    store.save_mission_plan(plan)
    return run


def decide_approval_gate(store: SQLiteStore, gate_id: str, approved: bool) -> ApprovalGate:
    gate = store.get_approval_gate(gate_id)
    if gate is None:
        raise ValueError(f"Approval gate not found: {gate_id}")
    decided = gate.model_copy(update={"status": "approved" if approved else "rejected", "decidedAt": now_iso()})
    store.save_approval_gate(decided)
    if gate.missionStepId:
        step = store.get_mission_step(gate.missionStepId)
        if step is not None:
            _update_step(store, step, status="blocked" if not approved else "completed", output={"approvalGateStatus": decided.status})
    return decided


def plan_detail(store: SQLiteStore, mission_plan_id: str) -> MissionPlanDetail | None:
    plan = store.get_mission_plan(mission_plan_id)
    if plan is None:
        return None
    return MissionPlanDetail(**plan.model_dump(), steps=store.list_mission_steps(plan.id))


def _florida_business_steps(plan_id: str, now: str) -> List[MissionStep]:
    rows = [
        ("Identify Florida niches", "Market Intelligence", "Market Trends Agent", "Identify promising Florida local business niches.", "low", False, []),
        ("Create Florida lead candidates", "Local Business", "Florida Local Business Scout", "Create candidate lead research tasks for Jacksonville, Tallahassee, Orlando, and Tampa.", "low", False, [0]),
        ("Classify digital presence", "Local Business", "Digital Presence Detective", "Check website, social, Google Business, and funnel status.", "low", False, [1]),
        ("Audit websites", "Local Business", "Website Audit Agent", "Audit homepage only for leads with websites.", "medium", False, [2]),
        ("Evaluate no-website leads", "Local Business", "No-Website Opportunity Agent", "Score missing or unknown website opportunities.", "low", False, [2]),
        ("Generate offers", "Local Business", "Offer Strategy Agent", "Create suggested service offers from detected weaknesses.", "low", False, [3, 4]),
        ("Draft outreach", "Local Business", "Outreach Draft Agent", "Draft email and DM copy only. Do not send.", "medium", False, [5]),
        ("Review risk and quality", "Command", "Critic / Risk Agent", "Reject weak opportunities and flag approval requirements.", "medium", False, [6]),
        ("Rank opportunities", "Command", "Alfonzo - Boss Agent", "Summarize strongest leads, rejected leads, next actions, and approval needs.", "low", False, [7]),
        ("Approval before contact", "Command", "Alfonzo - Boss Agent", "Require explicit approval before email, DM, posting, paid API usage, purchase, deletion, or external action.", "high", True, [8]),
    ]
    steps: List[MissionStep] = []
    for index, (title, division, agent, description, risk, approval, dependency_indexes) in enumerate(rows, start=1):
        steps.append(
            MissionStep(
                id=new_id(),
                missionPlanId=plan_id,
                stepNumber=index,
                title=title,
                description=description,
                division=division,
                assignedAgent=agent,
                dependsOnStepIds=[steps[dependency].id for dependency in dependency_indexes],
                riskLevel=risk,
                approvalRequired=approval,
                input={"mode": "placeholder", "guardrail": "research_and_draft_only"},
                createdAt=now,
                updatedAt=now,
            )
        )
    return steps


def _general_steps(plan_id: str, goal: str, now: str) -> List[MissionStep]:
    return [
        MissionStep(id=new_id(), missionPlanId=plan_id, stepNumber=1, title="Clarify objective", description=f"Convert '{goal}' into a concrete local mission.", division="Command", assignedAgent="Alfonzo - Boss Agent", riskLevel="low", requiredTools=["deterministic-local-reasoning", "local-database"], createdAt=now, updatedAt=now),
        MissionStep(id=new_id(), missionPlanId=plan_id, stepNumber=2, title="Risk review", description="Identify approval gates before any external action.", division="Command", assignedAgent="Critic / Risk Agent", riskLevel="low", requiredTools=["deterministic-local-reasoning", "local-database"], createdAt=now, updatedAt=now),
    ]


def _required_tools_for_step(step: MissionStep) -> List[str]:
    tools = ["deterministic-local-reasoning", "local-database"]
    if step.title == "Identify Florida niches":
        tools.append("rss-news-fetch")
    if step.title == "Audit websites":
        tools.append("website-homepage-fetch")
    if step.title == "Approval before contact":
        tools.append("email-send")
    return tools


def _check_and_record_step_tools(store: SQLiteStore, plan_id: str, step: MissionStep) -> dict:
    execution_ids: List[str] = []
    required_tools = step.requiredTools or _required_tools_for_step(step)
    for tool_id in required_tools:
        execution = execute_tool(
            store,
            ToolExecutionRequest(
                toolId=tool_id,
                agentName=step.assignedAgent,
                division=step.division,
                requestedAction=f"safe_step:{step.title}",
                missionPlanId=plan_id,
                missionStepId=step.id,
                riskLevel=step.riskLevel,
                inputPreview=step.description,
            ),
        )
        execution_ids.append(execution.id)
        if execution.status == "approval_required":
            return {
                "status": "approval_required",
                "executionIds": execution_ids,
                "approvalGateId": execution.approvalGateId,
                "reason": execution.outputPreview,
            }
        if execution.status in {"blocked", "failed"}:
            return {
                "status": "blocked",
                "executionIds": execution_ids,
                "reason": execution.error or execution.outputPreview,
            }
    return {"status": "allowed", "executionIds": execution_ids, "reason": "Required tools are available for safe local use."}


def _run_step_artifacts(store: SQLiteStore, step: MissionStep, context: dict) -> dict:
    runners: dict[str, Callable[[], dict]] = {
        "Identify Florida niches": lambda: _trend_output(store),
        "Create Florida lead candidates": lambda: _florida_scan_output(store),
        "Classify digital presence": lambda: _count_output(store, "digital_presence_audits", "Digital presence records reviewed."),
        "Audit websites": lambda: _count_output(store, "website_audits", "Homepage-only website audits reviewed."),
        "Evaluate no-website leads": lambda: _lead_output(store, "No-website opportunities evaluated from lead records."),
        "Generate offers": lambda: _lead_output(store, "Service offers generated for qualified leads."),
        "Draft outreach": lambda: _lead_output(store, "Draft-only outreach prepared. No sends queued."),
        "Review risk and quality": lambda: _risk_output(store),
        "Rank opportunities": lambda: _rank_output(store),
        "Clarify objective": lambda: {"result": "Objective converted into a local mission plan."},
        "Risk review": lambda: {"result": "External, paid, destructive, or reputation-impacting actions require approval."},
    }
    return runners.get(step.title, lambda: {"result": "Safe local step completed."})()


def _build_step_prompt(step: MissionStep, artifacts: dict, context: dict) -> str:
    return (
        f"Task: {step.title}\n"
        f"Instruction: {step.description}\n"
        f"Artifacts: {json.dumps(artifacts, default=str)}\n"
        f"Prior steps: {list(context.keys())}\n"
        "Return a concise safe-step output. Do not claim any external action."
    )


def _trend_output(store: SQLiteStore) -> dict:
    run = run_market_trends_research(store, "Florida local business opportunity categories")
    return {"researchRunId": run.id, "opportunities": len(run.opportunityIds), "summary": "Trend categories staged for Alfonzo review."}


def _florida_scan_output(store: SQLiteStore) -> dict:
    workflow = run_florida_business_scan(store, FloridaBusinessScanRequest(city="all", maxLeads=8, mode="placeholder"))
    return {"workflowRunId": workflow.id, "createdLeadIds": workflow.createdLeadIds, "summary": "Florida lead candidates analyzed with draft-only outputs."}


def _count_output(store: SQLiteStore, table: str, summary: str) -> dict:
    counters = {
        "digital_presence_audits": len(store.list_digital_presence_audits()),
        "website_audits": len(store.list_website_audits()),
    }
    return {"count": counters.get(table, 0), "summary": summary}


def _lead_output(store: SQLiteStore, summary: str) -> dict:
    leads = store.list_leads()
    return {"leadCount": len(leads), "draftReady": len([lead for lead in leads if lead.outreachDraft]), "summary": summary}


def _risk_output(store: SQLiteStore) -> dict:
    leads = store.list_leads()
    strong = [lead.businessName for lead in leads if lead.opportunityScore >= 75 and (lead.confidenceScore or 0) >= 45][:5]
    weak = [lead.businessName for lead in leads if lead.opportunityScore < 55][:5]
    return {"strongCandidates": strong, "deprioritized": weak, "approvalRequiredBeforeContact": True}


def _rank_output(store: SQLiteStore) -> dict:
    summarize_lessons(store)
    leads = sorted(store.list_leads(), key=lambda lead: (lead.opportunityScore, lead.confidenceScore or 0), reverse=True)
    best = [
        {
            "businessName": lead.businessName,
            "city": lead.city,
            "score": lead.opportunityScore,
            "confidence": lead.confidenceScore,
            "difficulty": lead.difficultyScore,
            "suggestedOffer": lead.suggestedOffer,
        }
        for lead in leads[:5]
    ]
    rejected = [lead.businessName for lead in leads if lead.opportunityScore < 55][:5]
    return {"bestLeads": best, "rejectedOrDeprioritized": rejected, "nextAction": "Review drafts and approve only specific outreach actions."}


def _create_task(store: SQLiteStore, plan_id: str, step: MissionStep, task_type: str) -> AgentTask:
    now = now_iso()
    task = AgentTask(id=new_id(), missionPlanId=plan_id, missionStepId=step.id, agentName=step.assignedAgent, taskType=task_type, input=step.input, status="running", createdAt=now, updatedAt=now)
    return store.save_agent_task(task)


def _create_approval_gate(store: SQLiteStore, plan: MissionPlan, step: MissionStep) -> ApprovalGate:
    now = now_iso()
    return store.save_approval_gate(
        ApprovalGate(
            id=new_id(),
            missionPlanId=plan.id,
            missionStepId=step.id,
            approvalType="external_contact",
            reason="Outreach/contact is external-facing and reputation-impacting.",
            requestedAction="Approve a specific email, DM, post, paid API call, purchase, deletion, or external action before execution.",
            status="pending",
            createdAt=now,
        )
    )


def _update_step(store: SQLiteStore, step: MissionStep, **updates) -> MissionStep:
    updated = step.model_copy(update={**updates, "updatedAt": now_iso()})
    return store.save_mission_step(updated)


def _dependencies_completed(store: SQLiteStore, step: MissionStep) -> bool:
    for dependency_id in step.dependsOnStepIds:
        dependency = store.get_mission_step(dependency_id)
        if dependency is None or dependency.status != "completed":
            return False
    return True


def _boss_summary(store: SQLiteStore, plan_id: str, status: str) -> str:
    leads = sorted(store.list_leads(), key=lambda lead: (lead.opportunityScore, lead.confidenceScore or 0), reverse=True)
    best = ", ".join(f"{lead.businessName} ({lead.opportunityScore}/100)" for lead in leads[:3]) or "no qualified leads yet"
    weak = ", ".join(lead.businessName for lead in leads if lead.opportunityScore < 55) or "none explicitly rejected yet"
    prompt = (
        "Write the final Boss Agent summary for this run. State what was done, strongest opportunities, what needs approval, and next action.\n"
        f"Run status: {status}\nStrongest opportunities: {best}\nDeprioritized: {weak}"
    )
    execution = execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Alfonzo - Boss Agent",
            division="Command",
            taskType="final_summary",
            prompt=prompt,
            missionPlanId=plan_id,
            riskLevel="low",
            requiredCapabilities=["planning", "review"],
            context={"status": status, "best": best, "weak": weak},
        ),
    )
    return str(execution.output.get("text") or execution.output.get("preview") or "Alfonzo summary unavailable.")


def _is_florida_business_goal(goal: str) -> bool:
    text = goal.lower()
    return "florida" in text or any(city.lower() in text for city in ["jacksonville", "tallahassee", "orlando", "tampa"]) or ("business" in text and ("web" in text or "social" in text))
