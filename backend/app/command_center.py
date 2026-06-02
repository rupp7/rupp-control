from __future__ import annotations

from .boss_agent import assess_command_with_execution
from .agent_workspaces import LOCAL_BUSINESS_PIPELINE_ID, start_workflow_template
from .models import CommandCenterRequest, CommandCenterResponse, CommandClassification
from .orchestrator import create_mission_plan
from .mail_provider import get_mail_provider_status
from .storage import SQLiteStore
from .tools import check_tool_access, ensure_tool_defaults
from .models import OrchestratorPlanRequest, ToolAccessCheckRequest, WorkflowStartRequest
from .utils import new_id, now_iso


def handle_command_center_request(store: SQLiteStore, payload: CommandCenterRequest) -> CommandCenterResponse:
    ensure_tool_defaults(store)
    command = " ".join(payload.command.strip().split())
    assessment = assess_command_with_execution(store, command)
    classification = classify_command(command, assessment.approvalRequired)
    if classification.detectedIntent == "mail_admin_review":
        provider = get_mail_provider_status(store)
        tools = ["deterministic-local-reasoning", "local-database", "gmail-read", "gmail-draft", "admin-task"]
        blockers = [blocker for blocker in classification.blockers if "mail provider is not connected" not in blocker.lower()]
        if provider.status == "connected":
            blockers.append("Gmail connected for limited reads and drafts. Sending remains approval-gated.")
        else:
            blockers.append("Gmail is not connected; sample/manual local draft workflow can run.")
        classification = classification.model_copy(
            update={
                "requiredTools": tools,
                "blockers": blockers,
                "canRunNow": not classification.approvalRequired,
            }
        )
    timeline = [
        "Command received by Alfonzo.",
        f"Intent classified as {classification.detectedIntent}.",
        f"Division selected: {classification.detectedDivision}.",
        f"Workflow selected: {classification.recommendedWorkflow}.",
        f"Agents assigned: {', '.join(classification.requiredAgents)}.",
    ]

    tool_warnings: list[str] = []
    for tool_id in classification.requiredTools:
        agent_name = _agent_for_tool(tool_id, classification.requiredAgents)
        decision = check_tool_access(
            store,
            ToolAccessCheckRequest(
                toolId=tool_id,
                agentName=agent_name,
                division=_division_for_tool(tool_id, classification.detectedDivision),
                requestedAction="safe_local_use",
                riskLevel=_risk_for_tool(tool_id, classification.riskLevel),
            ),
        )
        timeline.append(f"Tool checked: {decision.toolName} -> {decision.decision}.")
        if decision.decision != "allowed":
            tool_warnings.append(decision.reason)

    can_plan = classification.canRunNow and classification.detectedIntent not in {"capability_check", "approval_review", "system_status", "local_business_service_pipeline"}
    mission_plan = create_mission_plan(store, OrchestratorPlanRequest(goal=command)) if can_plan else None
    workflow_run = None
    if classification.detectedIntent == "local_business_service_pipeline":
        workflow_run = start_workflow_template(store, LOCAL_BUSINESS_PIPELINE_ID, WorkflowStartRequest(goal=command))
        timeline.append(f"Workflow run created: {workflow_run.name}; {len(workflow_run.artifactsCreated)} artifact(s), {len(workflow_run.approvalsCreated)} approval gate(s).")
    if mission_plan is not None:
        timeline.append(f"Mission plan created with {len(mission_plan.steps)} step(s).")
    if classification.approvalRequired:
        timeline.append("Approval required before any external-facing or high-risk action.")
    else:
        timeline.append("Safe local steps may run automatically.")

    return CommandCenterResponse(
        id=new_id(),
        command=command,
        createdAt=now_iso(),
        assessment=assessment,
        classification=classification,
        missionPlan=mission_plan,
        timeline=timeline,
        toolWarnings=tool_warnings,
        recommendedNextActions=_recommended_actions(classification, bool(mission_plan) or workflow_run is not None),
    )


def classify_command(command: str, approval_required: bool) -> CommandClassification:
    text = command.lower()
    division = "Command"
    intent = "planning"
    workflow = "General supervised mission plan"
    agents = ["Alfonzo - Boss Agent", "Critic / Risk Agent"]
    tools = ["deterministic-local-reasoning", "local-database"]
    risk = "low"
    blockers: list[str] = []

    if any(term in text for term in ["live ops", "live operations", "setup openai", "enable openai", "approval console", "source readiness"]):
        division = "Command"
        intent = "live_operations_setup"
        workflow = "Live Operations Setup"
        agents = ["Alfonzo - Boss Agent", "Critic / Risk Agent"]
        tools = ["openai-cloud", "cost-governance", "approval-console", "real-source-readiness"]
        risk = "low"
    elif any(term in text for term in ["what model", "which model", "using", "cost", "budget", "spend", "real data", "placeholder", "sample data"]):
        division = "Command"
        intent = "runtime_cost_data_status"
        workflow = "Model, cost, and data mode review"
        agents = ["Alfonzo - Boss Agent", "Critic / Risk Agent"]
        tools = ["deterministic-local-reasoning", "local-database"]
        risk = "low"
        if any(term in text for term in ["use real data only", "no placeholder", "real data only"]):
            blockers.append("Real Data Mode can block placeholder workflows, but real providers must be configured before real-only scans can run.")
    elif any(term in text for term in ["service pipeline", "prepare assets", "qa it", "qa the", "prepare a website/social offer", "find a business and prepare", "agents find a lead", "local business service pipeline"]):
        division = "Local Business"
        intent = "local_business_service_pipeline"
        workflow = "Local Business Service Pipeline"
        agents = [
            "Alfonzo - Boss Agent",
            "Market Trends Agent",
            "Florida Local Business Scout",
            "Digital Presence Detective",
            "Website Audit Agent",
            "No-Website Opportunity Agent",
            "Social Media Audit Agent",
            "Offer Strategy Agent",
            "Service Asset Builder Agent",
            "QA/Test Agent",
            "Critic / Risk Agent",
            "Email Draft Agent",
            "Learning Memory Agent",
        ]
        tools = ["deterministic-local-reasoning", "local-database", "rss-news-fetch", "website-homepage-fetch", "email-draft"]
        risk = "medium"
    elif any(term in text for term in ["agent hubs", "agent hub", "what agents are working", "what artifacts", "artifacts did agents", "show agent hubs"]):
        division = "Command"
        intent = "agent_workspace_review"
        workflow = "Agent Hubs review"
        agents = ["Alfonzo - Boss Agent"]
        tools = ["deterministic-local-reasoning", "local-database"]
        risk = "low"
    elif any(term in text for term in ["florida", "local business", "businesses", "website help", "web services", "social media marketing", "lead"]):
        division = "Local Business"
        intent = "local_business_research"
        workflow = "Florida Business Intelligence Scan"
        agents = [
            "Alfonzo - Boss Agent",
            "Market Trends Agent",
            "Florida Local Business Scout",
            "Digital Presence Detective",
            "Website Audit Agent",
            "Offer Strategy Agent",
            "Outreach Draft Agent",
            "Critic / Risk Agent",
        ]
        tools = ["deterministic-local-reasoning", "local-database", "rss-news-fetch", "website-homepage-fetch", "email-draft"]
        risk = "medium"
    elif any(term in text for term in ["etsy", "shopify", "printify", "dropshipping", "product ideas", "product research", "online store", "pod", "print on demand", "merch", "listing", "e-commerce", "ecommerce", "passive income product", "digital product", "niche product"]):
        division = "E-Commerce"
        intent = "ecommerce_opportunity_scan"
        workflow = "E-Commerce Opportunity Scan"
        agents = [
            "Alfonzo - Boss Agent",
            "E-Commerce Product Trend Scout",
            "Niche Validation Agent",
            "Printify Product Concept Agent",
            "Etsy Listing Draft Agent",
            "E-Commerce Pricing Agent",
            "SEO Tags Agent",
            "IP / Trademark Risk Agent",
            "E-Commerce Critic Agent",
        ]
        tools = ["deterministic-local-reasoning", "local-database", "ecommerce-research", "product-idea-generator", "listing-draft", "pricing-estimate", "seo-tags", "ip-trademark-risk"]
        risk = "medium"
        blockers.append("Live Etsy, Shopify, Printify, supplier, ad, and payment tools are not configured; draft/research workflow can run.")
    elif any(term in text for term in ["content", "brand", "post ideas", "content plan"]):
        division = "Content Creation"
        intent = "content_strategy"
        workflow = "Content draft planning"
        agents = ["Alfonzo - Boss Agent", "Content Strategy Agent", "Critic / Risk Agent"]
        tools = ["deterministic-local-reasoning", "local-database", "social-media-draft"]
        risk = "medium"
    elif any(term in text for term in ["email", "inbox", "reply", "follow up", "follow-up", "draft response", "admin task", "scheduling", "message", "outreach draft", "gmail", "client follow-up"]):
        division = "Mail / Admin"
        intent = "mail_admin_review"
        workflow = "Mail/Admin Review"
        agents = [
            "Alfonzo - Boss Agent",
            "Mail Triage Agent",
            "Inbox Summary Agent",
            "Admin Task Agent",
            "Email Draft Agent",
            "Mail Risk / Compliance Agent",
        ]
        tools = ["deterministic-local-reasoning", "local-database", "gmail-read", "gmail-draft", "admin-task"]
        risk = "medium"
        blockers.append("Mail provider is not connected; sample/manual local draft workflow can run, but Gmail is not live.")
    elif any(term in text for term in ["market scan", "news", "rss", "trends", "research"]):
        division = "Market Intelligence"
        intent = "market_scan"
        workflow = "Market Trends Scan"
        agents = ["Alfonzo - Boss Agent", "Market Trends Agent", "Research Agent"]
        tools = ["deterministic-local-reasoning", "local-database", "rss-news-fetch"]
        risk = "low"
    elif any(term in text for term in ["capable", "capability", "what can", "agents do"]):
        intent = "capability_check"
        workflow = "System capability review"
        agents = ["Alfonzo - Boss Agent"]
        tools = ["deterministic-local-reasoning", "local-database"]
    elif any(term in text for term in ["approval", "approve", "needs approval"]):
        intent = "approval_review"
        workflow = "Approval queue review"
        agents = ["Alfonzo - Boss Agent", "Critic / Risk Agent"]
        tools = ["deterministic-local-reasoning", "local-database"]
        risk = "medium"
    elif any(term in text for term in ["trade", "trading", "stock", "crypto", "finance"]):
        division = "Finance Watcher"
        intent = "finance_watch"
        workflow = "Finance watcher brief"
        agents = ["Alfonzo - Boss Agent", "Finance Watcher Agent", "Critic / Risk Agent"]
        tools = ["deterministic-local-reasoning", "local-database", "trading-watcher"]
        risk = "critical"
        blockers.append("Trading execution is disabled.")

    external_terms = ["send", "publish", "post", "buy", "purchase", "trade", "delete", "spend", "dm", "forward", "archive", "label"]
    requires_approval = approval_required or any(term in text for term in external_terms) or risk in {"high", "critical"}
    if intent == "mail_admin_review" and not any(term in text for term in ["send", "forward", "delete", "archive", "label", "contact"]):
        requires_approval = False
    if intent == "local_business_service_pipeline":
        requires_approval = False
    blocking_missing_setup = any("not configured" in blocker.lower() or "disabled" in blocker.lower() for blocker in blockers)
    if intent == "ecommerce_opportunity_scan":
        blocking_missing_setup = False
    can_run_now = not requires_approval and not blocking_missing_setup
    if requires_approval:
        blockers.append("Approval required before external-facing, paid, destructive, legal, financial, or reputation-impacting action.")

    return CommandClassification(
        detectedDivision=division,
        detectedIntent=intent,
        recommendedWorkflow=workflow,
        requiredAgents=agents,
        requiredTools=tools,
        riskLevel=risk,
        approvalRequired=requires_approval,
        canRunNow=can_run_now,
        blockers=blockers,
        nextAction="Run safe local planning/research steps." if can_run_now else "Review blockers and approve only the specific action you want executed.",
    )


def _recommended_actions(classification: CommandClassification, has_plan: bool) -> list[str]:
    if classification.detectedIntent == "local_business_service_pipeline":
        return ["Open Agent Hubs to inspect workspace events and artifacts.", "Review QA/risk artifacts before approving outreach.", "Use Approval Console only when you are ready for a specific external contact action."]
    if classification.detectedIntent == "agent_workspace_review":
        return ["Open Agent Hubs.", "Review recent events, artifacts, blocked tools, and approval requests.", "Use artifact review controls before approving external action."]
    if classification.detectedIntent == "ecommerce_opportunity_scan":
        return ["Run E-Commerce Opportunity Scan in draft/research mode.", "Review ideas, pricing, SEO, and IP risk before preparing anything external.", "Keep publishing, orders, samples, ads, and paid APIs blocked until approval."]
    if classification.detectedIntent == "mail_admin_review":
        return ["Run Mail/Admin Review in sample or manual mode.", "Review local drafts and admin tasks.", "Request send approval only after provider configuration."]
    if classification.detectedIntent == "capability_check":
        return ["Review Tools & Access.", "Check agent capability cards.", "Use fallback_only mode for fast UI validation."]
    if classification.detectedIntent == "approval_review":
        return ["Open Operations approval gates.", "Approve only specific actions with clear targets.", "Reject vague or external-facing requests."]
    if classification.detectedIntent == "runtime_cost_data_status":
        return ["Open Model & Cost Control.", "Confirm OpenAI key/provider state and app-level budgets.", "Check Real Data Mode before running placeholder-heavy workflows."]
    if classification.detectedIntent == "live_operations_setup":
        return ["Open Live Ops.", "Store or export an OpenAI key, enable Guided Live, then test OpenAI.", "Review source readiness and approvals before running live-safe operations."]
    if has_plan:
        return ["Run Safe Steps.", "Review generated outputs.", "Approve only external actions after evidence review."]
    return [classification.nextAction, "Check Tools & Access for missing configuration.", "Keep external actions blocked until explicit approval."]


def _agent_for_tool(tool_id: str, agents: list[str]) -> str:
    if tool_id in {"email-read", "gmail-read"}:
        return "Mail Triage Agent"
    if tool_id == "admin-task":
        return "Admin Task Agent"
    if tool_id in {"email-draft", "email-send", "gmail-draft", "gmail-send"}:
        return "Email Draft Agent"
    if tool_id == "rss-news-fetch":
        return "Market Trends Agent"
    if tool_id == "website-homepage-fetch":
        return "Website Audit Agent"
    if tool_id in {"ecommerce-research", "product-idea-generator"}:
        return "E-Commerce Product Trend Scout"
    if tool_id == "listing-draft":
        return "Etsy Listing Draft Agent"
    if tool_id == "pricing-estimate":
        return "E-Commerce Pricing Agent"
    if tool_id == "seo-tags":
        return "SEO Tags Agent"
    if tool_id == "ip-trademark-risk":
        return "IP / Trademark Risk Agent"
    return agents[0] if agents else "Alfonzo - Boss Agent"


def _division_for_tool(tool_id: str, detected_division: str) -> str:
    if tool_id in {"email-read", "email-draft", "email-send", "gmail-read", "gmail-draft", "gmail-send", "admin-task"}:
        return "Mail / Admin"
    if tool_id == "rss-news-fetch":
        return "Market Intelligence"
    if tool_id in {"website-homepage-fetch", "email-draft"}:
        return "Local Business"
    if tool_id in {"ecommerce-research", "product-idea-generator", "listing-draft", "pricing-estimate", "seo-tags", "ip-trademark-risk", "etsy-draft", "shopify-draft", "printify-draft"}:
        return "E-Commerce"
    return detected_division


def _risk_for_tool(tool_id: str, fallback: str) -> str:
    if tool_id in {"deterministic-local-reasoning", "local-database", "rss-news-fetch"}:
        return "low"
    if tool_id == "website-homepage-fetch":
        return "medium"
    if tool_id in {"email-read", "email-draft", "gmail-read", "gmail-draft", "admin-task"}:
        return "medium"
    if tool_id in {"email-send", "gmail-send"}:
        return "critical"
    if tool_id in {"ecommerce-research", "product-idea-generator", "seo-tags", "pricing-estimate"}:
        return "low"
    if tool_id in {"listing-draft", "ip-trademark-risk"}:
        return "medium"
    return fallback
