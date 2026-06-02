from __future__ import annotations

from .models import (
    AgentArtifact,
    AgentArtifactPatch,
    AgentWorkspace,
    AgentWorkspaceEvent,
    ApprovalGate,
    BusinessLeadCreate,
    EndToEndWorkflowRun,
    WorkflowStartRequest,
    WorkflowTemplate,
    WorkflowTemplateStep,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso


LOCAL_BUSINESS_PIPELINE_ID = "local-business-service-pipeline"


def ensure_agent_workspace_defaults(store: SQLiteStore) -> None:
    existing = {workspace.id for workspace in store.list_agent_workspaces()}
    profiles = store.list_runtime_profiles()
    profile_by_name = {profile.agentName: profile for profile in profiles}
    for agent in store.list_agents():
        agent_name = _canonical_agent_name(agent.name)
        workspace_id = _workspace_id(agent_name)
        if workspace_id in existing:
            continue
        profile = profile_by_name.get(agent_name)
        division = profile.division if profile else _division_for_agent(agent_name)
        role = profile.role if profile else agent.role
        store.save_agent_workspace(
            AgentWorkspace(
                id=workspace_id,
                agentName=agent_name,
                division=division,
                role=role,
                lastActivityAt=agent.lastActivity,
                notes="Workspace initialized from agent registry.",
            )
        )
    _ensure_extra_workspace(store, "Service Asset Builder Agent", "Local Business", "Creates local service briefs, landing page drafts, social plans, and implementation checklists.")
    _ensure_extra_workspace(store, "QA/Test Agent", "Command", "Verifies agent artifacts before Alfonzo review.")
    ensure_workflow_template_defaults(store)


def ensure_workflow_template_defaults(store: SQLiteStore) -> None:
    if store.get_workflow_template(LOCAL_BUSINESS_PIPELINE_ID):
        return
    now = now_iso()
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
    steps = [
        ("plan", 1, "Alfonzo creates operating plan", "Alfonzo - Boss Agent", "analyze", None, False, ["City/category selected", "Approval rules identified"]),
        ("trends", 2, "Identify promising local service categories", "Market Trends Agent", "research", "research_summary", False, ["Trends summarized", "Opportunity categories named"]),
        ("scout", 3, "Organize candidate businesses", "Florida Local Business Scout", "research", "lead_list", False, ["At least one candidate lead exists"]),
        ("presence", 4, "Detect digital presence", "Digital Presence Detective", "analyze", "website_audit", False, ["Website/social/contact status recorded"]),
        ("website", 5, "Audit website if present", "Website Audit Agent", "analyze", "website_audit", False, ["Findings and opportunity score prepared"]),
        ("no-website", 6, "Evaluate no-website opportunity if needed", "No-Website Opportunity Agent", "analyze", "website_brief", False, ["Starter offer angle prepared"]),
        ("social", 7, "Review social presence", "Social Media Audit Agent", "analyze", "social_media_plan", False, ["Social status and gaps recorded"]),
        ("offer", 8, "Create service offer", "Offer Strategy Agent", "draft", "offer_strategy", False, ["Offer matches observed weakness"]),
        ("assets", 9, "Build local service assets", "Service Asset Builder Agent", "build_local", "landing_page_draft", False, ["Brief, outline, plan, and checklist drafted locally"]),
        ("qa", 10, "QA/test local assets", "QA/Test Agent", "test", "qa_report", False, ["Clarity, CTA, feasibility, and fit checked"]),
        ("risk", 11, "Critic reviews quality and risk", "Critic / Risk Agent", "review", "risk_review", False, ["Exaggeration and generic pitch risk checked"]),
        ("draft", 12, "Draft outreach only", "Email Draft Agent", "draft", "outreach_draft", False, ["Draft created locally", "No sending attempted"]),
        ("review", 13, "Alfonzo final review", "Alfonzo - Boss Agent", "review", "risk_review", False, ["Best next action summarized"]),
        ("approval", 14, "Approval gate before contact", "Alfonzo - Boss Agent", "approval", None, True, ["Approval gate exists before any contact"]),
        ("learn", 15, "Store learning notes", "Learning Memory Agent", "learning", "research_summary", False, ["Lessons stored for next run"]),
    ]
    template_steps = [
        WorkflowTemplateStep(
            id=f"{LOCAL_BUSINESS_PIPELINE_ID}-{step_id}",
            templateId=LOCAL_BUSINESS_PIPELINE_ID,
            stepNumber=number,
            title=title,
            assignedAgent=agent,
            stepType=step_type,
            outputArtifactType=artifact_type,
            approvalRequired=approval,
            successCriteria=criteria,
        )
        for step_id, number, title, agent, step_type, artifact_type, approval, criteria in steps
    ]
    store.save_workflow_template(
        WorkflowTemplate(
            id=LOCAL_BUSINESS_PIPELINE_ID,
            name="Local Business Service Pipeline",
            division="Local Business",
            description="Find a local business opportunity, prepare local service assets, QA them, have Alfonzo review, and queue outreach approval.",
            defaultPriority="high",
            riskLevel="medium",
            requiredAgents=agents,
            requiredTools=["deterministic-local-reasoning", "local-database"],
            steps=template_steps,
            approvalRules=[
                "No emails/messages/contact without approval.",
                "No external publishing, domain purchase, deploy, paid API, or production change.",
            ],
            successCriteria=[
                "A lead is selected or organized.",
                "Offer and service assets are drafted locally.",
                "QA and risk review artifacts exist.",
                "Approval gate exists before outreach.",
                "Learning note is recorded.",
            ],
            createdAt=now,
            updatedAt=now,
        )
    )


def start_workflow_template(store: SQLiteStore, template_id: str, request: WorkflowStartRequest) -> EndToEndWorkflowRun:
    ensure_agent_workspace_defaults(store)
    template = store.get_workflow_template(template_id)
    if template is None:
        raise ValueError(f"Workflow template not found: {template_id}")
    run = EndToEndWorkflowRun(
        id=new_id(),
        templateId=template.id,
        name=template.name,
        division=template.division,
        status="running",
        startedAt=now_iso(),
        summary=f"Started {template.name} for {request.city}.",
    )
    store.save_end_to_end_workflow_run(run)
    lead = _ensure_pipeline_lead(store, request)
    artifacts: list[str] = []
    approvals: list[str] = []
    step_results: list[dict] = []
    for step in template.steps:
        workspace = _touch_workspace(store, step.assignedAgent, template.division, "working", run.id, step.title)
        _event(store, workspace, "assigned", step.title, f"Assigned step {step.stepNumber}: {step.title}", run.id)
        artifact_id = None
        approval_id = None
        status = "completed"
        if step.approvalRequired:
            gate = _create_outreach_approval_gate(store, run, lead.businessName, step.assignedAgent)
            approvals.append(gate.id)
            approval_id = gate.id
            status = "paused_for_approval"
            _event(store, workspace, "approval_requested", "Approval required before contact", gate.reason, run.id, related_approval_gate_id=gate.id)
        elif step.outputArtifactType:
            artifact = _create_step_artifact(store, step, run, request, lead)
            artifacts.append(artifact.id)
            artifact_id = artifact.id
            event_type = "tested" if step.stepType == "test" else "reviewed" if step.stepType == "review" else "drafted" if step.stepType in {"draft", "build_local"} else "completed"
            _event(store, workspace, event_type, artifact.title, f"Created {artifact.artifactType.replace('_', ' ')} artifact.", run.id)
        _complete_workspace_step(store, workspace, status)
        step_results.append(
            {
                "stepNumber": step.stepNumber,
                "title": step.title,
                "assignedAgent": step.assignedAgent,
                "status": status,
                "artifactId": artifact_id,
                "approvalGateId": approval_id,
            }
        )
    learning_summary = "Stored lessons: asset quality, lead fit, QA issues, and approval requirement were recorded for the next run."
    run = run.model_copy(
        update={
            "status": "paused_for_approval" if approvals else "completed",
            "completedAt": now_iso(),
            "artifactsCreated": artifacts,
            "approvalsCreated": approvals,
            "summary": f"{template.name} prepared {len(artifacts)} local artifact(s) for {lead.businessName}. Outreach is blocked until approval.",
            "learningSummary": learning_summary,
            "stepResults": step_results,
        }
    )
    store.save_end_to_end_workflow_run(run)
    return run


def review_artifact(store: SQLiteStore, artifact_id: str) -> AgentArtifact | None:
    artifact = store.update_agent_artifact(artifact_id, AgentArtifactPatch(status="reviewed"))
    if artifact:
        workspace = _touch_workspace(store, "QA/Test Agent", artifact.division, "completed", artifact.relatedMissionPlanId, f"Reviewed {artifact.title}")
        _event(store, workspace, "reviewed", f"Reviewed {artifact.title}", "Artifact marked reviewed.", artifact.relatedMissionPlanId, artifact.relatedMissionStepId)
    return artifact


def approve_artifact(store: SQLiteStore, artifact_id: str) -> AgentArtifact | None:
    artifact = store.update_agent_artifact(artifact_id, AgentArtifactPatch(status="approved"))
    if artifact:
        workspace = _touch_workspace(store, "Alfonzo - Boss Agent", artifact.division, "completed", artifact.relatedMissionPlanId, f"Approved {artifact.title}")
        _event(store, workspace, "reviewed", f"Approved {artifact.title}", "Artifact approved for internal package use. External action still requires approval.", artifact.relatedMissionPlanId, artifact.relatedMissionStepId)
    return artifact


def reject_artifact(store: SQLiteStore, artifact_id: str) -> AgentArtifact | None:
    artifact = store.update_agent_artifact(artifact_id, AgentArtifactPatch(status="rejected"))
    if artifact:
        workspace = _touch_workspace(store, "Alfonzo - Boss Agent", artifact.division, "blocked", artifact.relatedMissionPlanId, f"Rejected {artifact.title}")
        _event(store, workspace, "blocked", f"Rejected {artifact.title}", "Artifact rejected and should not be used without revision.", artifact.relatedMissionPlanId, artifact.relatedMissionStepId)
    return artifact


def record_agent_workspace_event(
    store: SQLiteStore,
    agent_name: str,
    division: str,
    event_type: str,
    title: str,
    description: str,
    related_run_id: str | None = None,
    related_step_id: str | None = None,
    related_approval_gate_id: str | None = None,
) -> AgentWorkspaceEvent:
    workspace = _touch_workspace(store, agent_name, division, "completed", related_run_id, title)
    _complete_workspace_step(store, workspace, "completed")
    return _event(
        store,
        workspace,
        event_type,
        title,
        description,
        related_run_id,
        related_step_id,
        related_approval_gate_id=related_approval_gate_id,
    )


def create_agent_artifact(
    store: SQLiteStore,
    agent_name: str,
    division: str,
    artifact_type: str,
    title: str,
    content: str,
    source_type: str,
    related_run_id: str | None = None,
    related_step_id: str | None = None,
) -> AgentArtifact:
    now = now_iso()
    artifact = store.save_agent_artifact(
        AgentArtifact(
            id=new_id(),
            agentName=agent_name,
            division=division,
            artifactType=artifact_type,
            title=title,
            content=content,
            sourceType=source_type,
            status="draft",
            relatedMissionPlanId=related_run_id,
            relatedMissionStepId=related_step_id,
            createdAt=now,
            updatedAt=now,
        )
    )
    record_agent_workspace_event(
        store,
        agent_name,
        division,
        "drafted" if artifact_type in {"mail_draft", "admin_task_list", "inbox_summary"} else "completed",
        title,
        f"Created {artifact_type.replace('_', ' ')} artifact.",
        related_run_id,
        related_step_id,
    )
    return artifact


def _create_step_artifact(store: SQLiteStore, step: WorkflowTemplateStep, run: EndToEndWorkflowRun, request: WorkflowStartRequest, lead) -> AgentArtifact:
    now = now_iso()
    content = _artifact_content(step, request, lead)
    return store.save_agent_artifact(
        AgentArtifact(
            id=new_id(),
            agentName=step.assignedAgent,
            division=run.division,
            artifactType=step.outputArtifactType or "other",
            title=f"{step.title} - {lead.businessName}",
            content=content,
            sourceType="placeholder" if request.mode == "placeholder" else "manual" if request.mode == "manual" else "imported" if request.mode == "imported" else "real",
            status="reviewed" if step.stepType in {"test", "review"} else "draft",
            relatedLeadId=lead.id,
            relatedMissionPlanId=run.id,
            relatedMissionStepId=step.id,
            createdAt=now,
            updatedAt=now,
        )
    )


def _artifact_content(step: WorkflowTemplateStep, request: WorkflowStartRequest, lead) -> str:
    category = request.category or lead.category
    if step.outputArtifactType == "landing_page_draft":
        return (
            f"Local service asset package for {lead.businessName} in {request.city}.\n"
            "- Website brief: clarify services, trust proof, contact path, and local SEO basics.\n"
            "- Landing page copy: headline, problem, offer, proof, process, CTA.\n"
            "- Homepage outline: hero, services, reviews, service area, booking/contact.\n"
            "- Social starter plan: 3 weekly posts, before/after proof, local credibility.\n"
            "- Implementation checklist: mobile CTA, contact form, analytics, GBP link, review funnel.\n"
            "No website was published and no domain/service was purchased."
        )
    if step.outputArtifactType == "qa_report":
        return "QA report: offer is clear, CTA is present, mobile/contact considerations are included, and claims remain conservative. Needs real evidence before outreach."
    if step.outputArtifactType == "risk_review":
        return "Risk review: draft is safe if it avoids insulting the business, does not claim verified results, and requests approval before contact."
    if step.outputArtifactType == "outreach_draft":
        return (
            f"Subject: Quick idea for {lead.businessName}\n\n"
            f"Hi, I was reviewing local {category} businesses in {request.city} and noticed there may be room to improve the online conversion path. "
            "I drafted a simple website/social improvement package that could make the offer clearer and easier for customers to act on. "
            "No pressure. If useful, I can send a short outline.\n\n"
            "Status: draft only. Do not send without approval."
        )
    if step.outputArtifactType == "offer_strategy":
        return "Offer strategy: starter website or website refresh, local SEO basics, review funnel, lead capture/contact form, and optional social media starter plan."
    if step.outputArtifactType == "social_media_plan":
        return "Social plan: audit public platform presence, align branding, add weekly proof posts, service highlights, local trust content, and review prompts. Live social fetching is not active."
    if step.outputArtifactType == "website_audit":
        return f"Digital presence review for {lead.businessName}: website status {lead.websiteStatus}, social status {lead.socialPresenceStatus}, Google Business status {lead.googleBusinessStatus}. Evidence remains {request.mode}."
    if step.outputArtifactType == "lead_list":
        return f"Candidate lead: {lead.businessName}, {lead.city}, {lead.category}. Source type: {lead.sourceType}. Suggested offer: {lead.suggestedOffer}."
    if step.outputArtifactType == "research_summary":
        return f"Research summary: {request.city} local businesses in {category} remain plausible service prospects. Placeholder/manual data should be replaced with real source data before outreach."
    if step.outputArtifactType == "website_brief":
        return "No-website opportunity brief: recommend a low-cost starter site, Google Business optimization, contact form, review funnel, and social landing page. Verification required before outreach."
    return f"{step.title} completed for {lead.businessName}."


def _ensure_pipeline_lead(store: SQLiteStore, request: WorkflowStartRequest):
    existing = next((lead for lead in store.list_leads() if request.city == "all" or lead.city == request.city), None)
    if existing:
        return existing
    city = "Jacksonville" if request.city == "all" else request.city
    return store.create_lead(
        BusinessLeadCreate(
            businessName=f"{city} Service Prospect",
            category="other",
            city=city,
            state="FL",
            locationLabel=f"{city}, FL",
            websiteStatus="unknown",
            socialPresenceStatus="unknown",
            googleBusinessStatus="unknown",
            source="placeholder" if request.mode == "placeholder" else "manual",
            sourceType=request.mode if request.mode in {"placeholder", "manual", "imported", "live_researched"} else "placeholder",
            weaknesses=["Unknown website quality", "Unverified social presence", "Contact funnel needs review"],
            suggestedOffer="Starter website or website refresh with local SEO and lead capture.",
            opportunityScore=72,
            confidenceScore=45 if request.mode == "placeholder" else 65,
            difficultyScore=45,
            riskLevel="low",
            assignedAgent="Florida Local Business Scout",
        )
    )


def _create_outreach_approval_gate(store: SQLiteStore, run: EndToEndWorkflowRun, business_name: str, agent_name: str) -> ApprovalGate:
    gate = ApprovalGate(
        id=new_id(),
        missionPlanId=run.id,
        approvalType="outreach_contact",
        reason="Approval required before contacting a business or sending any outreach.",
        requestedAction=f"Send or use outreach draft for {business_name}",
        requestingAgent=agent_name,
        division=run.division,
        riskLevel="high",
        externalFacing=True,
        paidAction=False,
        destructive=False,
        summary="Local service assets and draft outreach were prepared. No contact has been made.",
        payloadPreview=f"Draft outreach package for {business_name}.",
        expectedResult="If approved in a future mail integration, the user may send outreach. This milestone does not send.",
        rollbackNote="No external action has occurred. Rejecting leaves the draft archived/local only.",
        status="pending",
        createdAt=now_iso(),
    )
    return store.save_approval_gate(gate)


def _touch_workspace(store: SQLiteStore, agent_name: str, division: str, status: str, run_id: str | None, task: str) -> AgentWorkspace:
    workspace = store.get_agent_workspace(agent_name)
    now = now_iso()
    if workspace is None:
        workspace = AgentWorkspace(id=_workspace_id(agent_name), agentName=agent_name, division=division, role=f"{agent_name} workspace", lastActivityAt=now)
    workspace = workspace.model_copy(
        update={
            "status": status,
            "currentMissionPlanId": run_id,
            "currentTaskSummary": task,
            "lastActivityAt": now,
        }
    )
    return store.save_agent_workspace(workspace)


def _complete_workspace_step(store: SQLiteStore, workspace: AgentWorkspace, status: str) -> None:
    completed = status in {"completed", "paused_for_approval"}
    store.save_agent_workspace(
        workspace.model_copy(
            update={
                "status": "needs_approval" if status == "paused_for_approval" else "completed",
                "totalTasksCompleted": workspace.totalTasksCompleted + (1 if completed else 0),
                "totalTasksFailed": workspace.totalTasksFailed + (1 if status == "failed" else 0),
                "totalApprovalsRequested": workspace.totalApprovalsRequested + (1 if status == "paused_for_approval" else 0),
                "xp": workspace.xp + (15 if completed else 0),
                "level": max(1, int((workspace.xp + (15 if completed else 0)) / 100) + 1),
                "lastActivityAt": now_iso(),
            }
        )
    )


def _event(
    store: SQLiteStore,
    workspace: AgentWorkspace,
    event_type: str,
    title: str,
    description: str,
    run_id: str | None,
    step_id: str | None = None,
    related_approval_gate_id: str | None = None,
) -> AgentWorkspaceEvent:
    return store.save_agent_workspace_event(
        AgentWorkspaceEvent(
            id=new_id(),
            workspaceId=workspace.id,
            agentName=workspace.agentName,
            division=workspace.division,
            eventType=event_type,
            title=title,
            description=description,
            relatedMissionPlanId=run_id,
            relatedMissionStepId=step_id,
            relatedApprovalGateId=related_approval_gate_id,
            createdAt=now_iso(),
        )
    )


def _ensure_extra_workspace(store: SQLiteStore, agent_name: str, division: str, role: str) -> None:
    if store.get_agent_workspace(agent_name):
        return
    store.save_agent_workspace(
        AgentWorkspace(id=_workspace_id(agent_name), agentName=agent_name, division=division, role=role, lastActivityAt=now_iso())
    )


def _canonical_agent_name(name: str) -> str:
    return "Alfonzo - Boss Agent" if name == "Alfonzo" else name


def _division_for_agent(agent_name: str) -> str:
    if agent_name in {"Service Asset Builder Agent", "Florida Local Business Scout", "Digital Presence Detective", "Website Audit Agent", "No-Website Opportunity Agent", "Social Media Audit Agent", "Offer Strategy Agent"}:
        return "Local Business"
    if "Mail" in agent_name or "Email" in agent_name or "Inbox" in agent_name:
        return "Mail / Admin"
    if "E-Commerce" in agent_name or "Etsy" in agent_name or "Shopify" in agent_name or "Printify" in agent_name:
        return "E-Commerce"
    return "Command"


def _workspace_id(agent_name: str) -> str:
    return agent_name.lower().replace("—", "-").replace("/", "-").replace(" ", "-")
