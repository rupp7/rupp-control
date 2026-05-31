from __future__ import annotations

import json
from typing import List

from .agent_executor import execute_agent
from .agents import get_agent_registry
from .models import AgentExecutionRequest, BossAgentAssessment, MissionCategory, MissionCreate, MissionPriority, RiskLevel
from .storage import SQLiteStore
from .utils import new_id, now_iso


def _includes_any(text: str, terms: List[str]) -> bool:
    return any(term in text for term in terms)


def _category(command: str) -> MissionCategory:
    if _includes_any(command, ["code", "build", "bug", "tauri", "react", "typescript", "test"]):
        return "coding"
    if _includes_any(command, ["local business", "businesses", "lead", "leads", "web services", "social media marketing", "local seo", "outreach", "website audit", "social audit"]):
        return "local_business"
    if _includes_any(command, ["shopify", "etsy", "printify", "listing", "product", "store", "ecommerce"]):
        return "ecommerce"
    if _includes_any(command, ["stock", "trade", "trading", "market", "portfolio", "finance", "crypto", "option"]):
        return "finance"
    if _includes_any(command, ["news", "rss", "intel", "headline", "monitor"]):
        return "news"
    if _includes_any(command, ["n8n", "workflow", "automate", "automation", "webhook"]):
        return "automation"
    if _includes_any(command, ["research", "compare", "source", "investigate", "brief"]):
        return "research"
    if _includes_any(command, ["plan", "strategy", "roadmap", "mission", "draft", "remember", "note"]):
        return "planning"
    return "other"


def _agent_id(category: MissionCategory) -> str:
    return {
        "research": "research",
        "coding": "builder",
        "ecommerce": "ecommerce",
        "finance": "finance-watcher",
        "news": "news-intel",
        "automation": "automation",
        "local_business": "local-business-scout",
        "planning": "operator",
        "other": "critic-risk",
    }[category]


def _approval_required(command: str) -> bool:
    return _includes_any(
        command,
        [
            "execute trade",
            "place trade",
            "buy stock",
            "sell stock",
            "buy crypto",
            "sell crypto",
            "post listing",
            "publish listing",
            "publish",
            "send email",
            "send message",
            "send sms",
            "spend",
            "paid api",
            "purchase",
            "delete file",
            "delete files",
            "production setting",
            "change production",
            "deploy to production",
        ],
    )


def _risk(command: str, category: MissionCategory, approval_required: bool) -> RiskLevel:
    if approval_required:
        return "critical"
    if category in {"finance", "ecommerce"} and not _includes_any(command, ["draft", "prepare", "plan", "summarize"]):
        return "high"
    if _includes_any(command, ["production", "launch", "customer", "credential", "secret"]):
        return "high"
    if category in {"coding", "automation", "local_business", "finance", "ecommerce"}:
        return "medium"
    return "low"


def _priority(risk: RiskLevel, command: str) -> MissionPriority:
    if risk == "critical":
        return "critical"
    if risk == "high" or _includes_any(command, ["urgent", "asap", "today", "now"]):
        return "high"
    if risk == "medium":
        return "medium"
    return "low"


def assess_command(user_command: str) -> BossAgentAssessment:
    concise = " ".join(user_command.strip().split())
    normalized = concise.lower()
    category = _category(normalized)
    approval_required = _approval_required(normalized)
    risk = _risk(normalized, category, approval_required)
    priority = _priority(risk, normalized)
    agent_id = _agent_id(category)
    agents = get_agent_registry()
    agent = next((candidate for candidate in agents if candidate.id == agent_id), agents[0])
    blockers: List[str] = []

    if len(concise) < 24:
        blockers.append("Command is vague: missing target, constraint, or deliverable.")
    if approval_required:
        blockers.append("Explicit approval required before external or irreversible execution.")

    objective_by_category = {
        "research": "Produce a sourced research brief with concrete options and unresolved questions.",
        "coding": "Deliver a scoped code change while preserving Mission Control workflows.",
        "ecommerce": "Prepare marketplace work as a draft unless approval is granted for posting.",
        "finance": "Analyze finance signals without executing trades or moving money.",
        "news": "Monitor and summarize relevant intel without creating external side effects.",
        "automation": "Design an automation workflow with approval gates before activation.",
        "local_business": "Scan for local business opportunities, audit weaknesses, draft offers, and stop before outreach is sent.",
        "planning": "Convert the request into executable missions with constraints and success criteria.",
        "other": "Clarify the objective and reduce ambiguity before assigning execution.",
    }
    next_action = (
        "Create a mission in needs-approval state and block execution until approved."
        if approval_required
        else "Create a scoped mission and run only local reversible work."
    )
    recommended = concise[:72] if concise else "Clarify mission objective"

    return BossAgentAssessment(
        id=new_id(),
        command=user_command,
        createdAt=now_iso(),
        brutalAssessment="Too vague. Define the target, constraint, and expected output."
        if len(concise) < 24
        else "Usable, but Alfonzo will keep execution bounded and approval-gated.",
        objective=objective_by_category[category],
        recommendedMission=recommended,
        assignedAgent=agent.name,
        priority=priority,
        riskLevel=risk,
        approvalRequired=approval_required,
        requiredTools=["Local backend", "Mission queue", "Activity log", "Approval gate", agent.name],
        blockers=blockers,
        nextAction=next_action,
        reason="Guardrails require approval for external, destructive, paid, financial, publishing, or message-sending actions."
        if approval_required
        else "This can be converted into a supervised local mission without external execution.",
        suggestedMission=MissionCreate(
            title=recommended,
            description=f"{objective_by_category[category]} Alfonzo next action: {next_action}",
            priority=priority,
            assignedAgentId=agent.id,
            category=category,
            requiresApproval=approval_required,
        ),
    )


def assess_command_with_execution(store: SQLiteStore, user_command: str) -> BossAgentAssessment:
    assessment = assess_command(user_command)
    execution = execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Alfonzo - Boss Agent",
            division="Command",
            taskType="strategic_review",
            prompt=(
                "Return JSON with brutalAssessment, nextAction, reason, and objectiveRefinement. Be blunt and operational.\n"
                f"User goal: {user_command}\n"
                f"Draft objective: {assessment.objective}\n"
                f"Draft agent: {assessment.assignedAgent}\n"
                f"Approval required: {assessment.approvalRequired}\n"
                f"Draft next action: {assessment.nextAction}"
            ),
            riskLevel=assessment.riskLevel,
            requiredCapabilities=["reasoning", "planning"],
            context={
                "approvalRequired": assessment.approvalRequired,
                "assignedAgent": assessment.assignedAgent,
                "priority": assessment.priority,
            },
        ),
    )
    parsed = _parse_json_fragment(execution.output.get("text", ""))
    updates = {
        "executionMode": execution.executionMode,
        "selectedProvider": execution.selectedProvider,
        "selectedModel": execution.selectedModel,
        "routeReason": execution.routeReason,
    }
    if parsed:
        updates["brutalAssessment"] = parsed.get("brutalAssessment", assessment.brutalAssessment)
        updates["nextAction"] = parsed.get("nextAction", assessment.nextAction)
        updates["reason"] = parsed.get("reason", assessment.reason)
        updates["objective"] = parsed.get("objectiveRefinement", assessment.objective)
    else:
        preview = execution.output.get("preview") or execution.output.get("text")
        updates["brutalAssessment"] = f"{assessment.brutalAssessment} [{execution.executionMode.replace('_', ' ')}: {preview}]"
    return assessment.model_copy(update=updates)


def _parse_json_fragment(raw_text: str) -> dict:
    start = raw_text.find("{")
    end = raw_text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}
    try:
        payload = json.loads(raw_text[start : end + 1])
        return payload if isinstance(payload, dict) else {}
    except json.JSONDecodeError:
        return {}
