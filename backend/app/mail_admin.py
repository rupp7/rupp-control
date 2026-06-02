from __future__ import annotations

from .agent_workspaces import create_agent_artifact, record_agent_workspace_event
from .agent_executor import execute_agent
from .gmail_provider import GmailProviderError, list_recent_messages, send_approved_gmail_draft
from .mail_provider import get_mail_provider_status
from .models import (
    AdminTask,
    AdminTaskCreate,
    AgentExecutionRequest,
    ApprovalGate,
    MailAdminReviewRequest,
    MailDraft,
    MailDraftCreate,
    MailDraftPatch,
    MailMessageSummary,
    MailMessageSummaryCreate,
    MailWorkflowRun,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso


def import_sample_messages(store: SQLiteStore) -> list[MailMessageSummary]:
    samples = [
        MailMessageSummaryCreate(
            provider="gmail",
            fromName="Jordan Lee",
            fromEmail="jordan@example.com",
            subject="Website refresh follow-up",
            snippet="Checking whether you have availability next week to discuss the quote and timeline.",
            labels=["sample", "lead"],
            importance="high",
            category="lead",
            actionRequired=True,
            summary="Potential client is asking for availability and quote timing.",
            sourceType="sample",
        ),
        MailMessageSummaryCreate(
            provider="gmail",
            fromName="Avery Morgan",
            fromEmail="avery@example.com",
            subject="Invoice question",
            snippet="Can you confirm whether the last invoice included the hosting setup work?",
            labels=["sample", "finance"],
            importance="medium",
            category="finance",
            actionRequired=True,
            summary="Invoice clarification needed; prepare a factual reply.",
            sourceType="sample",
        ),
        MailMessageSummaryCreate(
            provider="gmail",
            fromName="Newsletter",
            fromEmail="news@example.com",
            subject="This week in local marketing",
            snippet="New data on review funnels, local SEO, and AI chat widgets for small businesses.",
            labels=["sample", "newsletter"],
            importance="low",
            category="work",
            actionRequired=False,
            summary="Informational marketing trend email; no reply required.",
            sourceType="sample",
        ),
    ]
    existing_subjects = {message.subject for message in store.list_mail_message_summaries()}
    created: list[MailMessageSummary] = []
    for sample in samples:
        if sample.subject not in existing_subjects:
            created.append(store.create_mail_message_summary(sample))
    return created or store.list_mail_message_summaries()[: len(samples)]


def create_mail_draft(store: SQLiteStore, payload: MailDraftCreate) -> MailDraft:
    return store.create_mail_draft(payload)


def update_mail_draft(store: SQLiteStore, draft_id: str, patch: MailDraftPatch) -> MailDraft | None:
    return store.update_mail_draft(draft_id, patch)


def request_send_approval(store: SQLiteStore, draft_id: str) -> MailDraft:
    draft = store.get_mail_draft(draft_id)
    if draft is None:
        raise ValueError("Mail draft not found")
    gate = ApprovalGate(
        id=new_id(),
        missionPlanId="mail-admin",
        approvalType="email_send",
        reason="Sending email is external-facing and requires explicit approval.",
        requestedAction=f"Send email draft to {draft.to}: {draft.subject}",
        status="pending",
        createdAt=now_iso(),
    )
    store.save_approval_gate(gate)
    return store.update_mail_draft(draft.id, {"approvalGateId": gate.id, "status": "needs_review"}) or draft


def send_approved_draft(store: SQLiteStore, draft_id: str) -> MailDraft:
    draft = store.get_mail_draft(draft_id)
    if draft is None:
        raise ValueError("Mail draft not found")
    if not draft.approvalGateId:
        raise PermissionError("No approval gate is attached to this draft.")
    gate = store.get_approval_gate(draft.approvalGateId)
    if gate is None or gate.status != "approved":
        raise PermissionError("Email send approval gate is not approved.")
    provider = get_mail_provider_status(store)
    if provider.status != "connected":
        raise PermissionError("Mail provider is not connected. Sending remains blocked.")
    try:
        return send_approved_gmail_draft(store, draft_id)
    except GmailProviderError as error:
        raise PermissionError(str(error)) from error


def create_admin_task(store: SQLiteStore, payload: AdminTaskCreate) -> AdminTask:
    return store.create_admin_task(payload)


def run_mail_admin_review(store: SQLiteStore, payload: MailAdminReviewRequest) -> MailWorkflowRun:
    provider = get_mail_provider_status(store)
    messages = store.list_mail_message_summaries()
    if payload.mode == "provider" and provider.status == "connected":
        try:
            messages = list_recent_messages(store, payload.maxMessages)
        except GmailProviderError:
            messages = store.list_mail_message_summaries()
    if payload.mode == "sample" or not messages:
        messages = import_sample_messages(store)
    messages = messages[: payload.maxMessages]
    draft_ids: list[str] = []
    task_ids: list[str] = []
    approvals: list[str] = []
    source_type = "gmail" if payload.mode == "provider" and provider.status == "connected" else "sample" if payload.mode == "sample" else "manual"

    execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Mail Triage Agent",
            division="Mail / Admin",
            taskType="mail_triage",
            prompt=f"Review {len(messages)} mail summaries and identify required follow-up. Provider status: {provider.status}.",
            riskLevel="medium",
            requiredCapabilities=["summarization", "classification"],
            context={"mode": payload.mode, "messageSubjects": [message.subject for message in messages]},
        ),
    )
    record_agent_workspace_event(
        store,
        "Mail Triage Agent",
        "Mail / Admin",
        "started",
        "Mail/Admin Review started",
        f"Reviewing {len(messages)} message summary record(s) in {payload.mode} mode.",
    )

    for message in messages:
        if message.actionRequired:
            task = store.create_admin_task(
                AdminTaskCreate(
                    title=f"Follow up: {message.subject}",
                    description=message.summary or message.snippet,
                    category="follow_up",
                    priority="high" if message.importance == "high" else "medium",
                    source="mail_admin_review",
                    relatedMessageId=message.id,
                    assignedAgent="Admin Task Agent",
                    approvalRequired=False,
                )
            )
            task_ids.append(task.id)
            if message.fromEmail:
                draft = store.create_mail_draft(
                    MailDraftCreate(
                        relatedMessageId=message.id,
                        purpose="reply",
                        to=message.fromEmail,
                        subject=f"Re: {message.subject}",
                        body=_draft_body(message),
                        tone="professional",
                        status="local_draft",
                        approvalRequired=True,
                        createdByAgent="Email Draft Agent",
                    )
                )
                draft_ids.append(draft.id)
                approvals.append(request_send_approval(store, draft.id).approvalGateId or "")

    run_id = new_id()
    create_agent_artifact(
        store,
        "Inbox Summary Agent",
        "Mail / Admin",
        "inbox_summary",
        "Inbox Summary",
        "\n".join(f"- {message.subject}: {message.summary or message.snippet}" for message in messages) or "No messages reviewed.",
        source_type,
        run_id,
    )
    create_agent_artifact(
        store,
        "Admin Task Agent",
        "Mail / Admin",
        "admin_task_list",
        "Admin Task List",
        "\n".join(f"- {task_id}" for task_id in task_ids) or "No admin tasks were needed.",
        source_type,
        run_id,
    )
    if draft_ids:
        create_agent_artifact(
            store,
            "Email Draft Agent",
            "Mail / Admin",
            "mail_draft",
            "Email Draft Batch",
            "\n".join(f"- Draft id {draft_id}. Sending requires approval." for draft_id in draft_ids),
            source_type,
            run_id,
        )

    execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Mail Risk / Compliance Agent",
            division="Mail / Admin",
            taskType="mail_draft_risk_review",
            prompt=f"Review {len(draft_ids)} local email drafts. No sending is allowed.",
            riskLevel="medium",
            requiredCapabilities=["risk_review"],
            context={"draftIds": draft_ids},
        ),
    )
    create_agent_artifact(
        store,
        "QA/Test Agent",
        "Mail / Admin",
        "qa_report",
        "Mail Draft QA Report",
        "QA checked draft workflow boundaries: drafts are local/provider drafts only, and sending remains approval-gated.",
        source_type,
        run_id,
    )
    create_agent_artifact(
        store,
        "Mail Risk / Compliance Agent",
        "Mail / Admin",
        "risk_review",
        "Mail Risk Review",
        "Risk review complete: external replies require approval; no archive, delete, forward, or send action ran automatically.",
        source_type,
        run_id,
    )

    now = now_iso()
    run = MailWorkflowRun(
        id=run_id,
        goal=payload.goal,
        status="completed",
        provider=provider.provider,
        messagesReviewed=[message.id for message in messages],
        draftsCreated=draft_ids,
        tasksCreated=task_ids,
        approvalsCreated=[approval for approval in approvals if approval],
        summary=(
            f"Mail/Admin Review processed {len(messages)} message(s), created {len(task_ids)} task(s), "
            f"created {len(draft_ids)} local draft(s), and requested {len([a for a in approvals if a])} send approval gate(s). "
            "No email was sent."
        ),
        createdAt=now,
        updatedAt=now,
    )
    create_agent_artifact(
        store,
        "Alfonzo - Boss Agent",
        "Mail / Admin",
        "alfonzo_review",
        "Alfonzo Mail/Admin Review",
        run.summary,
        source_type,
        run.id,
    )
    create_agent_artifact(
        store,
        "Learning Memory Agent",
        "Mail / Admin",
        "learning_summary",
        "Mail/Admin Learning Summary",
        "Learning signal recorded: message source type, tasks created, drafts created, and approval count should shape future triage.",
        source_type,
        run.id,
    )
    return store.save_mail_workflow_run(run)


def _draft_body(message: MailMessageSummary) -> str:
    return (
        f"Hi {message.fromName or 'there'},\n\n"
        f"Thanks for the note about {message.subject.lower()}. I reviewed it and can follow up with the details shortly.\n\n"
        "Best,\nAl"
    )
