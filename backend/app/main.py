import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .agent_executor import execute_agent
from .agent_workspaces import (
    approve_artifact,
    ensure_agent_workspace_defaults,
    reject_artifact,
    review_artifact,
    start_workflow_template,
)
from .autonomous import (
    ensure_autonomous_defaults,
    get_run_state,
    list_cycles,
    list_routines,
    patch_routine,
    pause_run,
    resume_run,
    run_autonomous_cycle,
    stop_run,
)
from .command_center import handle_command_center_request
from .cost_governance import check_cost, cost_summary, ensure_cost_defaults, ensure_cost_settings, update_cost_settings
from .database import resolve_db_path
from .boss_agent import assess_command_with_execution
from .execution_intelligence import (
    classify_model_info,
    get_alfonzo_status,
    generate_execution_recommendations,
    get_execution_status,
    optimize_for_machine,
    reset_execution_settings,
)
from .ecommerce import (
    create_pricing_analysis,
    create_product_concept,
    draft_listing,
    generate_product_ideas,
    run_ecommerce_opportunity_scan,
    run_ip_risk_review,
    validate_niche,
)
from .local_business_scout import run_local_business_scout
from .live_operations import (
    enable_live_pilot,
    enable_guided_live,
    ensure_live_operations_settings,
    live_operations_status,
    operations_activity_summary,
    pause_live_operations,
    preview_run_cost,
    source_readiness,
    test_alfonzo_live,
    update_live_operations_settings,
)
from .market_trends import create_missions_from_opportunities, run_market_trends_research
from .mail_admin import (
    create_admin_task as create_mail_admin_task,
    create_mail_draft,
    import_sample_messages,
    request_send_approval,
    run_mail_admin_review,
    send_approved_draft,
    update_mail_draft,
)
from .gmail_provider import (
    GmailProviderError,
    build_auth_url,
    create_gmail_draft,
    disconnect_gmail,
    get_message_detail as get_gmail_message_detail,
    handle_oauth_callback,
    list_recent_messages as list_recent_gmail_messages,
    send_approved_gmail_draft,
    test_gmail_connection,
)
from .mail_provider import get_mail_provider_status, test_mail_provider
from .ollama_client import OllamaClient, OllamaError
from .openai_keychain import delete_openai_api_key, keychain_status, store_openai_api_key
from .openai_provider import openai_status, test_openai_provider, update_openai_settings
from .production_readiness import operations_live_summary as build_operations_live_summary
from .production_readiness import production_readiness_status
from .model_roles import ensure_model_role_defaults, update_model_role_config
from .orchestrator import create_mission_plan, decide_approval_gate, plan_detail, run_mission_plan
from .runtime import ensure_runtime_defaults, refresh_model_provider_statuses, route_model
from .real_data import ensure_real_data_settings, update_real_data_settings
from .slack_provider import (
    SlackProviderError,
    list_channels as list_slack_channels,
    post_message as post_slack_message,
    post_test_message as post_slack_test_message,
    record_inbound_command,
    slack_status,
    socket_status,
    sync_agent_event as sync_slack_agent_event,
    sync_approval as sync_slack_approval,
    test_slack,
)
from .tools import check_tool_access, ensure_tool_defaults, execute_tool
from .learning import generate_learning_insights, recalculate_agent_performance, recalculate_scoring_adjustments
from .florida_intelligence import (
    audit_website,
    audit_website_for_lead,
    draft_outreach,
    evaluate_no_website,
    generate_market_profiles,
    generate_offer,
    record_outcome,
    run_digital_presence_audit,
    run_florida_business_scan,
    summarize_lessons,
)
from .models import (
    BossAgentAssessRequest,
    BusinessLead,
    BusinessLeadCreate,
    BusinessLeadPatch,
    DigitalPresenceAudit,
    EcommerceFeedback,
    EcommerceFeedbackCreate,
    EcommerceNiche,
    EcommerceNicheCreate,
    EcommerceOpportunityScanRequest,
    EcommerceProductIdea,
    EcommerceProductIdeaCreate,
    EcommerceProductIdeaPatch,
    EcommerceWorkflowRun,
    FloridaBusinessScanRequest,
    LeadOutcome,
    LeadOutcomeCreate,
    LeadResearchTaskCreate,
    LearningMemory,
    LearningMemoryCreate,
    LocalMarketProfile,
    MarketOpportunity,
    Mission,
    MissionCreate,
    MissionPlan,
    MissionPlanDetail,
    OrchestratorPlanRequest,
    OrchestratorRun,
    ApprovalGate,
    AgentArtifact,
    AgentArtifactPatch,
    AgentRuntimeProfile,
    AgentRuntimeProfileCreate,
    AgentRuntimeProfilePatch,
    AgentFeedback,
    AgentFeedbackCreate,
    AgentExecutionRequest,
    AgentExecutionResult,
    AgentPerformanceSummary,
    AgentWorkspace,
    AgentWorkspaceEvent,
    AlfonzoStatus,
    AdminTask,
    AdminTaskCreate,
    AdminTaskPatch,
    AutonomousRoutine,
    AutonomousRoutinePatch,
    AutonomousRunCycle,
    AutonomousRunState,
    BackupResponse,
    CommandCenterRequest,
    CommandCenterResponse,
    CostCheckRequest,
    CostDecision,
    CostGovernanceSettings,
    CostGovernanceSettingsPatch,
    CostSummary,
    Division,
    DatabaseStatusResponse,
    ExecutionOptimizationRecommendation,
    ExecutionSettings,
    ExecutionSettingsPatch,
    ExecutionStatus,
    IntegrityCheckResponse,
    IPRiskReview,
    KanbanBoard,
    KanbanBoardCreate,
    KanbanCard,
    KanbanCardCreate,
    KanbanCardPatch,
    LeadFeedback,
    LeadFeedbackCreate,
    LearningInsight,
    ListingDraft,
    LiveAlfonzoTestResult,
    LiveOperationsSettings,
    LiveOperationsSettingsPatch,
    LiveOperationsStatus,
    LiveRunCostPreview,
    LiveRunCostPreviewRequest,
    ModelPricingConfig,
    ModelPricingConfigPatch,
    ModelProvider,
    ModelProviderPatch,
    ModelRoleConfig,
    ModelRoleConfigPatch,
    ModelRouteDecision,
    ModelRouteRequest,
    MissionFeedback,
    MissionFeedbackCreate,
    OllamaGenerateRequest,
    OllamaGenerateResponse,
    OllamaBenchmarkRequest,
    OllamaBenchmarkResult,
    OllamaHealthResponse,
    OllamaModelInfo,
    OpenAIProviderSettings,
    OpenAIProviderSettingsPatch,
    OpenAIProviderStatus,
    OpenAIKeychainStatus,
    OpenAIKeychainStoreRequest,
    OperationsActivitySummary,
    OperationsLiveSummary,
    PricingAnalysis,
    ProductionReadinessStatus,
    ProductConcept,
    GmailAuthUrlResponse,
    GmailDraftCreateRequest,
    GmailMessageDetail,
    MailAdminReviewRequest,
    MailDraft,
    MailDraftCreate,
    MailDraftPatch,
    MailMessageSummary,
    MailProviderStatus,
    MailWorkflowRun,
    RecommendationFeedback,
    RecommendationFeedbackCreate,
    RouteFeedback,
    RouteFeedbackCreate,
    ResetLocalDataRequest,
    ResetLocalDataResponse,
    ScoringAdjustment,
    ScoringAdjustmentPatch,
    SlackChannelMapping,
    SlackChannelMappingCreate,
    SlackChannelMappingPatch,
    SlackCommandRecord,
    SlackMessageRecord,
    SlackPostTestMessageRequest,
    SlackProviderStatus,
    SlackSocketStatus,
    SlackSyncAgentEventRequest,
    SlackSyncApprovalRequest,
    SystemExportResponse,
    ToolAccessCheckRequest,
    ToolAccessDecision,
    ToolDefinition,
    ToolDefinitionPatch,
    ToolExecutionRecord,
    ToolExecutionRequest,
    ToolPermission,
    ToolPermissionPatch,
    RealDataSettings,
    RealDataSettingsPatch,
    UsageLedgerEntry,
    WebsiteAudit,
    WorkflowStartRequest,
    WorkflowTemplate,
    EndToEndWorkflowRun,
    SourceReadinessItem,
    WebsiteAuditCreate,
    TrendItem,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso
from .workflows import run_local_business_scan

APP_DIR = Path(__file__).resolve().parent
DB_PATH = resolve_db_path()
logger = logging.getLogger("mission-control-backend")

store = SQLiteStore(DB_PATH)
ensure_runtime_defaults(store)
ensure_tool_defaults(store)
ensure_autonomous_defaults(store)
ensure_model_role_defaults(store)
ensure_cost_defaults(store)
ensure_real_data_settings(store)
ensure_live_operations_settings(store)
ensure_agent_workspace_defaults(store)
if not store.list_kanban_boards():
    now = now_iso()
    store.save_kanban_board(
        KanbanBoard(
            id="mission-control-board",
            name="Mission Control Operations",
            division="Command",
            source="internal",
            enabled=True,
            createdAt=now,
            updatedAt=now,
        )
    )
get_mail_provider_status(store)
logger.warning(
    "Mission Control backend database initialized at %s (schema v%s). Warnings: %s",
    store.db_path,
    store.schema_version,
    len(store.get_database_status().warnings),
)

app = FastAPI(title="Mission Control Local Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420", "http://127.0.0.1:1420", "tauri://localhost"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, dict) else {"message": str(exc.detail)}
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": detail.get("error", "request_error"),
            "message": detail.get("message", str(exc.detail)),
            "code": detail.get("code"),
            "details": detail.get("details"),
            "recommendedAction": detail.get("recommendedAction", "Review the request and retry."),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "message": "Request body or parameters did not match the API schema.",
            "code": "invalid_request",
            "details": exc.errors(),
            "recommendedAction": "Check required fields, enum values, and payload shape.",
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled backend error")
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": str(exc) or "Unexpected backend error.",
            "code": "backend_exception",
            "details": None,
            "recommendedAction": "Refresh backend status, run the smoke test, and inspect backend logs.",
        },
    )


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "mode": "local",
        "database": str(store.db_path),
        "schemaVersion": store.schema_version,
        "externalApisEnabled": False,
        "emailSendingEnabled": False,
        "tradingEnabled": False,
        "commercePostingEnabled": False,
    }


@app.get("/agents")
def agents():
    ensure_runtime_defaults(store)
    return store.list_agents()


@app.post("/boss-agent/assess")
def boss_agent_assess(payload: BossAgentAssessRequest):
    return assess_command_with_execution(store, payload.userCommand)


@app.post("/command-center/submit", response_model=CommandCenterResponse)
def command_center_submit(payload: CommandCenterRequest):
    return handle_command_center_request(store, payload)


@app.get("/missions", response_model=list[Mission])
def list_missions():
    return store.list_missions()


@app.post("/missions", response_model=Mission)
def create_mission(payload: MissionCreate):
    return store.create_mission(payload)


@app.post("/orchestrator/plan", response_model=MissionPlanDetail)
def orchestrator_plan(payload: OrchestratorPlanRequest):
    return create_mission_plan(store, payload)


@app.post("/orchestrator/run/{mission_plan_id}", response_model=OrchestratorRun)
def orchestrator_run(mission_plan_id: str):
    try:
        return run_mission_plan(store, mission_plan_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/orchestrator/runs", response_model=list[OrchestratorRun])
def orchestrator_runs():
    return store.list_orchestrator_runs()


@app.get("/agent-workspaces", response_model=list[AgentWorkspace])
def agent_workspaces():
    ensure_agent_workspace_defaults(store)
    return store.list_agent_workspaces()


@app.get("/agent-workspaces/{agent_name}", response_model=AgentWorkspace)
def agent_workspace(agent_name: str):
    ensure_agent_workspace_defaults(store)
    workspace = store.get_agent_workspace(agent_name)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Agent workspace not found.")
    return workspace


@app.get("/agent-workspaces/{agent_name}/events", response_model=list[AgentWorkspaceEvent])
def agent_workspace_events(agent_name: str):
    ensure_agent_workspace_defaults(store)
    return store.list_agent_workspace_events(agent_name)


@app.get("/agent-workspace-events", response_model=list[AgentWorkspaceEvent])
def all_agent_workspace_events():
    ensure_agent_workspace_defaults(store)
    return store.list_agent_workspace_events()


@app.get("/agent-artifacts", response_model=list[AgentArtifact])
def agent_artifacts():
    return store.list_agent_artifacts()


@app.get("/agent-artifacts/{artifact_id}", response_model=AgentArtifact)
def agent_artifact(artifact_id: str):
    artifact = store.get_agent_artifact(artifact_id)
    if artifact is None:
        raise HTTPException(status_code=404, detail="Agent artifact not found.")
    return artifact


@app.patch("/agent-artifacts/{artifact_id}", response_model=AgentArtifact)
def patch_agent_artifact(artifact_id: str, payload: AgentArtifactPatch):
    artifact = store.update_agent_artifact(artifact_id, payload)
    if artifact is None:
        raise HTTPException(status_code=404, detail="Agent artifact not found.")
    return artifact


@app.post("/agent-artifacts/{artifact_id}/review", response_model=AgentArtifact)
def review_agent_artifact(artifact_id: str):
    artifact = review_artifact(store, artifact_id)
    if artifact is None:
        raise HTTPException(status_code=404, detail="Agent artifact not found.")
    return artifact


@app.post("/agent-artifacts/{artifact_id}/approve", response_model=AgentArtifact)
def approve_agent_artifact(artifact_id: str):
    artifact = approve_artifact(store, artifact_id)
    if artifact is None:
        raise HTTPException(status_code=404, detail="Agent artifact not found.")
    return artifact


@app.post("/agent-artifacts/{artifact_id}/reject", response_model=AgentArtifact)
def reject_agent_artifact(artifact_id: str):
    artifact = reject_artifact(store, artifact_id)
    if artifact is None:
        raise HTTPException(status_code=404, detail="Agent artifact not found.")
    return artifact


@app.get("/workflow-templates", response_model=list[WorkflowTemplate])
def workflow_templates():
    ensure_agent_workspace_defaults(store)
    return store.list_workflow_templates()


@app.get("/workflow-templates/{template_id}", response_model=WorkflowTemplate)
def workflow_template(template_id: str):
    ensure_agent_workspace_defaults(store)
    template = store.get_workflow_template(template_id)
    if template is None:
        raise HTTPException(status_code=404, detail="Workflow template not found.")
    return template


@app.post("/workflow-templates/{template_id}/start", response_model=EndToEndWorkflowRun)
def start_workflow_template_endpoint(template_id: str, payload: WorkflowStartRequest):
    try:
        return start_workflow_template(store, template_id, payload)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/workflow-runs", response_model=list[EndToEndWorkflowRun])
def end_to_end_workflow_runs():
    return store.list_end_to_end_workflow_runs()


@app.get("/workflow-runs/{workflow_run_id}", response_model=EndToEndWorkflowRun)
def end_to_end_workflow_run(workflow_run_id: str):
    run = store.get_end_to_end_workflow_run(workflow_run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    return run


@app.get("/mission-plans", response_model=list[MissionPlan])
def mission_plans():
    return store.list_mission_plans()


@app.get("/mission-plans/{mission_plan_id}", response_model=MissionPlanDetail)
def mission_plan(mission_plan_id: str):
    detail = plan_detail(store, mission_plan_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Mission plan not found")
    return detail


@app.get("/approval-gates", response_model=list[ApprovalGate])
def approval_gates():
    return store.list_approval_gates()


@app.get("/approvals", response_model=list[ApprovalGate])
def approvals():
    return store.list_approval_gates()


@app.get("/approvals/pending", response_model=list[ApprovalGate])
def approvals_pending():
    return [gate for gate in store.list_approval_gates() if gate.status == "pending"]


@app.patch("/approvals/{approval_gate_id}", response_model=ApprovalGate)
def approval_patch(approval_gate_id: str, payload: dict):
    gate = store.get_approval_gate(approval_gate_id)
    if gate is None:
        raise HTTPException(status_code=404, detail="Approval gate not found")
    allowed = {key: value for key, value in payload.items() if key in {"reason", "requestedAction"}}
    return store.save_approval_gate(gate.model_copy(update=allowed))


@app.post("/approvals/{approval_gate_id}/approve", response_model=ApprovalGate)
def approval_approve(approval_gate_id: str):
    try:
        return decide_approval_gate(store, approval_gate_id, True)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/approvals/{approval_gate_id}/reject", response_model=ApprovalGate)
def approval_reject(approval_gate_id: str):
    try:
        return decide_approval_gate(store, approval_gate_id, False)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/approval-gates/{approval_gate_id}/approve", response_model=ApprovalGate)
def approval_gate_approve(approval_gate_id: str):
    try:
        return decide_approval_gate(store, approval_gate_id, True)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/approval-gates/{approval_gate_id}/reject", response_model=ApprovalGate)
def approval_gate_reject(approval_gate_id: str):
    try:
        return decide_approval_gate(store, approval_gate_id, False)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/divisions", response_model=list[Division])
def divisions():
    ensure_runtime_defaults(store)
    return store.list_divisions()


@app.get("/agent-runtime-profiles", response_model=list[AgentRuntimeProfile])
def agent_runtime_profiles():
    ensure_runtime_defaults(store)
    return store.list_runtime_profiles()


@app.post("/agent-runtime-profiles", response_model=AgentRuntimeProfile)
def create_agent_runtime_profile(payload: AgentRuntimeProfileCreate):
    return store.create_runtime_profile(payload)


@app.patch("/agent-runtime-profiles/{profile_id}", response_model=AgentRuntimeProfile)
def patch_agent_runtime_profile(profile_id: str, payload: AgentRuntimeProfilePatch):
    profile = store.update_runtime_profile(profile_id, payload)
    if profile is None:
        raise HTTPException(status_code=404, detail="Agent runtime profile not found")
    return profile


@app.get("/model-providers", response_model=list[ModelProvider])
def model_providers():
    refresh_model_provider_statuses(store)
    return store.list_model_providers()


@app.patch("/model-providers/{provider_id}", response_model=ModelProvider)
def patch_model_provider(provider_id: str, payload: ModelProviderPatch):
    provider = store.update_model_provider(provider_id, payload)
    if provider is None:
        raise HTTPException(status_code=404, detail="Model provider not found")
    return provider


@app.get("/tools", response_model=list[ToolDefinition])
def tools():
    ensure_tool_defaults(store)
    return store.list_tool_definitions()


@app.get("/tools/permissions", response_model=list[ToolPermission])
def tool_permissions():
    ensure_tool_defaults(store)
    return store.list_tool_permissions()


@app.get("/tools/executions", response_model=list[ToolExecutionRecord])
def tool_executions():
    return store.list_tool_executions()


@app.get("/tools/access-decisions", response_model=list[ToolAccessDecision])
def tool_access_decisions():
    return store.list_tool_access_decisions()


@app.get("/tools/{tool_id}", response_model=ToolDefinition)
def tool_detail(tool_id: str):
    ensure_tool_defaults(store)
    tool = store.get_tool_definition(tool_id)
    if tool is None:
        raise HTTPException(status_code=404, detail="Tool not found")
    return tool


@app.patch("/tools/{tool_id}", response_model=ToolDefinition)
def patch_tool(tool_id: str, payload: ToolDefinitionPatch):
    ensure_tool_defaults(store)
    tool = store.update_tool_definition(tool_id, payload)
    if tool is None:
        raise HTTPException(status_code=404, detail="Tool not found")
    return tool


@app.patch("/tools/permissions/{permission_id}", response_model=ToolPermission)
def patch_tool_permission(permission_id: str, payload: ToolPermissionPatch):
    ensure_tool_defaults(store)
    permission = store.update_tool_permission(permission_id, payload)
    if permission is None:
        raise HTTPException(status_code=404, detail="Tool permission not found")
    return permission


@app.post("/tools/check-access", response_model=ToolAccessDecision)
def tool_check_access(payload: ToolAccessCheckRequest):
    return check_tool_access(store, payload)


@app.post("/tools/execute", response_model=ToolExecutionRecord)
def tool_execute(payload: ToolExecutionRequest):
    return execute_tool(store, payload)


@app.get("/slack/status", response_model=SlackProviderStatus)
def slack_provider_status():
    return slack_status(store)


@app.post("/slack/test", response_model=SlackProviderStatus)
def slack_provider_test():
    return test_slack(store)


@app.get("/slack/channels")
def slack_channels():
    try:
        return list_slack_channels(store)
    except SlackProviderError as exc:
        raise _slack_http_error(exc) from exc


@app.get("/slack/channel-mappings", response_model=list[SlackChannelMapping])
def slack_channel_mappings():
    return store.list_slack_channel_mappings()


@app.post("/slack/channel-mappings", response_model=SlackChannelMapping)
def slack_channel_mapping_create(mapping: SlackChannelMappingCreate):
    try:
        return store.create_slack_channel_mapping(mapping)
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "message": str(exc),
                "code": "duplicate_or_invalid_mapping",
                "recommendedAction": "Use a different purpose/channel pair or update the existing mapping.",
            },
        ) from exc


@app.patch("/slack/channel-mappings/{mapping_id}", response_model=SlackChannelMapping)
def slack_channel_mapping_patch(mapping_id: str, patch: SlackChannelMappingPatch):
    try:
        updated = store.update_slack_channel_mapping(mapping_id, patch)
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "message": str(exc),
                "code": "duplicate_or_invalid_mapping",
                "recommendedAction": "Use a different purpose/channel pair or update the existing mapping.",
            },
        ) from exc
    if updated is None:
        raise HTTPException(status_code=404, detail={"message": "Slack channel mapping not found."})
    return updated


@app.post("/slack/post-test-message", response_model=SlackMessageRecord)
def slack_post_test_message(request: SlackPostTestMessageRequest):
    channel_id = request.channelId
    if channel_id is None:
        mapping = next((item for item in store.list_slack_channel_mappings() if item.enabled), None)
        channel_id = mapping.slackChannelId if mapping else None
    if not channel_id:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "No Slack channel is mapped. Create or enable a channel mapping before posting.",
                "code": "missing_channel_mapping",
                "recommendedAction": "Map an existing Slack channel under Slack Integration.",
            },
        )
    try:
        return post_slack_test_message(store, channel_id, request.text)
    except SlackProviderError as exc:
        raise _slack_http_error(exc) from exc


@app.post("/slack/sync-agent-event", response_model=SlackMessageRecord)
def slack_sync_agent_event(request: SlackSyncAgentEventRequest):
    mapping = _slack_mapping_for_purpose(request.channelPurpose)
    if mapping is None:
        raise HTTPException(status_code=400, detail={"message": f"No enabled Slack mapping exists for {request.channelPurpose}."})
    try:
        return sync_slack_agent_event(store, request.eventId, mapping)
    except SlackProviderError as exc:
        raise _slack_http_error(exc) from exc


@app.post("/slack/sync-approval", response_model=SlackMessageRecord)
def slack_sync_approval(request: SlackSyncApprovalRequest):
    gate = store.get_approval_gate(request.approvalGateId)
    if gate is None:
        raise HTTPException(status_code=404, detail={"message": "Approval gate not found."})
    mapping = _slack_mapping_for_purpose(request.channelPurpose)
    if mapping is None:
        raise HTTPException(status_code=400, detail={"message": f"No enabled Slack mapping exists for {request.channelPurpose}."})
    try:
        return sync_slack_approval(store, gate, mapping)
    except SlackProviderError as exc:
        raise _slack_http_error(exc) from exc


@app.get("/slack/messages", response_model=list[SlackMessageRecord])
def slack_messages():
    return store.list_slack_message_records()


@app.get("/slack/commands", response_model=list[SlackCommandRecord])
def slack_commands():
    return store.list_slack_command_records()


@app.post("/slack/commands", response_model=SlackCommandRecord)
def slack_record_command(payload: dict):
    text = str(payload.get("text") or "")
    if not text.strip():
        raise HTTPException(status_code=400, detail={"message": "Slack command text is required."})
    return record_inbound_command(
        store,
        channel_id=str(payload.get("channelId") or "manual"),
        user_id=str(payload.get("userId") or "mission-control-user"),
        text=text,
    )


@app.get("/slack/socket/status", response_model=SlackSocketStatus)
def slack_socket_status():
    return socket_status()


@app.post("/slack/socket/start", response_model=SlackSocketStatus)
def slack_socket_start():
    status = socket_status()
    if not status.configured:
        return status
    return status.model_copy(update={"status": "stub_ready", "detail": "Socket Mode listener start is documented but not activated in this safe foundation build."})


@app.post("/slack/socket/stop", response_model=SlackSocketStatus)
def slack_socket_stop():
    return socket_status().model_copy(update={"connected": False, "status": "stopped", "detail": "Socket Mode listener is not running."})


@app.get("/kanban/boards", response_model=list[KanbanBoard])
def kanban_boards():
    return store.list_kanban_boards()


@app.post("/kanban/boards", response_model=KanbanBoard)
def kanban_board_create(board: KanbanBoardCreate):
    return store.create_kanban_board(board)


@app.get("/kanban/boards/{board_id}/cards", response_model=list[KanbanCard])
def kanban_board_cards(board_id: str):
    if store.get_kanban_board(board_id) is None:
        raise HTTPException(status_code=404, detail={"message": "Kanban board not found."})
    return store.list_kanban_cards(board_id)


@app.post("/kanban/boards/{board_id}/cards", response_model=KanbanCard)
def kanban_card_create(board_id: str, card: KanbanCardCreate):
    if store.get_kanban_board(board_id) is None:
        raise HTTPException(status_code=404, detail={"message": "Kanban board not found."})
    return store.create_kanban_card(board_id, card)


@app.patch("/kanban/cards/{card_id}", response_model=KanbanCard)
def kanban_card_patch(card_id: str, patch: KanbanCardPatch):
    updated = store.update_kanban_card(card_id, patch)
    if updated is None:
        raise HTTPException(status_code=404, detail={"message": "Kanban card not found."})
    return updated


@app.post("/kanban/cards/{card_id}/sync-to-slack", response_model=SlackMessageRecord)
def kanban_card_sync_to_slack(card_id: str):
    card = store.get_kanban_card(card_id)
    if card is None:
        raise HTTPException(status_code=404, detail={"message": "Kanban card not found."})
    mapping = _slack_mapping_for_purpose("kanban")
    if mapping is None:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "No enabled Slack kanban channel mapping exists.",
                "code": "missing_channel_mapping",
                "recommendedAction": "Map an existing Slack channel for the kanban purpose first.",
            },
        )
    text = f"*Kanban*: {card.title}\nStatus: {card.status.replace('_', ' ')} | Priority: {card.priority}\n{card.description}"
    try:
        record = post_slack_message(
            store,
            mapping.slackChannelId,
            text,
            channel_name=mapping.slackChannelName,
            message_type="kanban_card",
            related_agent_name=card.assignedAgent,
            related_workflow_run_id=card.relatedWorkflowRunId,
            related_approval_gate_id=card.relatedApprovalGateId,
            importance="important" if card.status in {"review", "blocked"} else "normal",
        )
    except SlackProviderError as exc:
        raise _slack_http_error(exc) from exc
    store.update_kanban_card(card_id, {"slackThreadTs": record.slackMessageTs, "lastSyncedToSlackAt": now_iso()})
    return record


@app.post("/model-router/route", response_model=ModelRouteDecision)
def model_router_route(payload: ModelRouteRequest):
    return route_model(store, payload)


@app.get("/model-router/decisions", response_model=list[ModelRouteDecision])
def model_router_decisions():
    return store.list_model_route_decisions()


@app.get("/model-roles", response_model=list[ModelRoleConfig])
def model_roles():
    ensure_model_role_defaults(store)
    return store.list_model_role_configs()


@app.patch("/model-roles/{role_id}", response_model=ModelRoleConfig)
def patch_model_role(role_id: str, payload: ModelRoleConfigPatch):
    role = update_model_role_config(store, role_id, payload)
    if role is None:
        raise HTTPException(status_code=404, detail="Model role config not found")
    return role


@app.get("/cost/settings", response_model=CostGovernanceSettings)
def cost_settings():
    return ensure_cost_settings(store)


@app.patch("/cost/settings", response_model=CostGovernanceSettings)
def patch_cost_settings(payload: CostGovernanceSettingsPatch):
    return update_cost_settings(store, payload)


@app.get("/cost/usage", response_model=list[UsageLedgerEntry])
def cost_usage():
    return store.list_usage_ledger()


@app.get("/cost/summary", response_model=CostSummary)
def cost_summary_endpoint():
    return cost_summary(store)


@app.post("/cost/check", response_model=CostDecision)
def cost_check(payload: CostCheckRequest):
    return check_cost(store, payload)


@app.post("/cost/reset-local-usage-ledger", response_model=dict)
def cost_reset_usage_ledger():
    store.reset_usage_ledger()
    return {"status": "reset", "message": "Local usage ledger and cost decisions were cleared."}


@app.get("/providers/openai/models-config", response_model=list[ModelPricingConfig])
def openai_models_config():
    ensure_cost_defaults(store)
    return [config for config in store.list_model_pricing_configs() if config.provider == "openai-cloud"]


@app.patch("/providers/openai/models-config/{config_id}", response_model=ModelPricingConfig)
def patch_openai_model_config(config_id: str, payload: ModelPricingConfigPatch):
    config = store.update_model_pricing_config(config_id, payload)
    if config is None:
        raise HTTPException(status_code=404, detail="Model pricing config not found")
    return config


@app.get("/real-data-settings", response_model=RealDataSettings)
def real_data_settings():
    return ensure_real_data_settings(store)


@app.patch("/real-data-settings", response_model=RealDataSettings)
def patch_real_data_settings(payload: RealDataSettingsPatch):
    return update_real_data_settings(store, payload)


@app.get("/live-operations/settings", response_model=LiveOperationsSettings)
def live_operations_settings():
    return ensure_live_operations_settings(store)


@app.patch("/live-operations/settings", response_model=LiveOperationsSettings)
def patch_live_operations_settings(payload: LiveOperationsSettingsPatch):
    return update_live_operations_settings(store, payload)


@app.get("/live-operations/status", response_model=LiveOperationsStatus)
def live_ops_status():
    return live_operations_status(store)


@app.post("/live-operations/enable-guided-live", response_model=LiveOperationsStatus)
def live_ops_enable_guided_live():
    return enable_guided_live(store)


@app.post("/live-operations/enable-live-pilot", response_model=LiveOperationsStatus)
def live_ops_enable_live_pilot():
    return enable_live_pilot(store)


@app.post("/live-operations/preview-run-cost", response_model=LiveRunCostPreview)
def live_ops_preview_run_cost(payload: LiveRunCostPreviewRequest):
    return preview_run_cost(store, payload)


@app.post("/live-operations/test-alfonzo-live", response_model=LiveAlfonzoTestResult)
def live_ops_test_alfonzo_live():
    return test_alfonzo_live(store)


@app.post("/live-operations/pause", response_model=LiveOperationsSettings)
def live_ops_pause():
    return pause_live_operations(store)


@app.get("/live-operations/source-readiness", response_model=list[SourceReadinessItem])
def live_ops_source_readiness():
    return source_readiness(store)


@app.get("/operations/activity-summary", response_model=OperationsActivitySummary)
def operations_summary():
    return operations_activity_summary(store)


@app.get("/operations/live-summary", response_model=OperationsLiveSummary)
def operations_live_summary():
    return build_operations_live_summary(store)


@app.get("/autonomous/run-state", response_model=AutonomousRunState)
def autonomous_run_state():
    return get_run_state(store)


@app.post("/autonomous/run", response_model=AutonomousRunCycle)
def autonomous_run():
    return run_autonomous_cycle(store)


@app.post("/autonomous/pause", response_model=AutonomousRunState)
def autonomous_pause():
    return pause_run(store)


@app.post("/autonomous/stop", response_model=AutonomousRunState)
def autonomous_stop():
    return stop_run(store)


@app.post("/autonomous/resume", response_model=AutonomousRunState)
def autonomous_resume():
    return resume_run(store)


@app.get("/autonomous/cycles", response_model=list[AutonomousRunCycle])
def autonomous_cycles():
    return list_cycles(store)


@app.get("/autonomous/routines", response_model=list[AutonomousRoutine])
def autonomous_routines():
    return list_routines(store)


@app.patch("/autonomous/routines/{routine_id}", response_model=AutonomousRoutine)
def autonomous_patch_routine(routine_id: str, payload: AutonomousRoutinePatch):
    routine = patch_routine(store, routine_id, payload)
    if routine is None:
        raise HTTPException(status_code=404, detail="Autonomous routine not found")
    return routine


@app.get("/execution-settings", response_model=ExecutionSettings)
def execution_settings():
    from .execution_intelligence import ensure_execution_settings

    return ensure_execution_settings(store)


@app.patch("/execution-settings", response_model=ExecutionSettings)
def patch_execution_settings(payload: ExecutionSettingsPatch):
    return store.update_execution_settings(payload)


@app.post("/execution-settings/reset-defaults", response_model=ExecutionSettings)
def execution_settings_reset_defaults():
    return reset_execution_settings(store)


@app.get("/execution-status", response_model=ExecutionStatus)
def execution_status():
    refresh_model_provider_statuses(store)
    return get_execution_status(store)


@app.get("/alfonzo/status", response_model=AlfonzoStatus)
def alfonzo_status():
    refresh_model_provider_statuses(store)
    return get_alfonzo_status(store)


@app.post("/execution/recommend-settings", response_model=list[ExecutionOptimizationRecommendation])
def execution_recommend_settings():
    return generate_execution_recommendations(store)


@app.post("/execution/optimize-for-machine", response_model=ExecutionSettings)
def execution_optimize_for_machine():
    return optimize_for_machine(store)


@app.get("/providers/ollama/health", response_model=OllamaHealthResponse)
def ollama_health():
    return OllamaClient().health()


@app.get("/providers/ollama/models", response_model=list[OllamaModelInfo])
def ollama_models():
    health = OllamaClient().health()
    if not health.available:
        return []
    return [classify_model_info(model) for model in health.models]


@app.get("/mail/provider-status", response_model=MailProviderStatus)
def mail_provider_status():
    return get_mail_provider_status(store)


@app.post("/mail/provider/test", response_model=MailProviderStatus)
def mail_provider_test():
    return test_mail_provider(store)


@app.get("/mail/gmail/status", response_model=MailProviderStatus)
def gmail_provider_status():
    return get_mail_provider_status(store)


@app.get("/mail/gmail/auth-url", response_model=GmailAuthUrlResponse)
def gmail_auth_url():
    return build_auth_url()


@app.get("/mail/gmail/oauth-callback", response_class=HTMLResponse)
def gmail_oauth_callback(code: str | None = None, error: str | None = None):
    if error:
        return HTMLResponse(
            f"<html><body><h2>Gmail connection failed</h2><p>{error}</p><p>You can close this window and return to Mission Control.</p></body></html>",
            status_code=400,
        )
    if not code:
        return HTMLResponse(
            "<html><body><h2>Gmail connection failed</h2><p>Missing OAuth code.</p></body></html>",
            status_code=400,
        )
    try:
        status = handle_oauth_callback(store, code)
    except GmailProviderError as provider_error:
        return HTMLResponse(
            f"<html><body><h2>Gmail connection failed</h2><p>{provider_error}</p><p>No tokens were stored in SQLite.</p></body></html>",
            status_code=400,
        )
    return HTMLResponse(
        f"<html><body><h2>Gmail connected</h2><p>Status: {status.status}</p><p>Account: {status.connectedEmail or 'connected'}</p><p>You can close this window and return to Mission Control.</p></body></html>"
    )


@app.post("/mail/gmail/disconnect", response_model=MailProviderStatus)
def gmail_disconnect():
    return disconnect_gmail(store)


@app.post("/mail/gmail/test", response_model=MailProviderStatus)
def gmail_test():
    return test_gmail_connection(store)


@app.get("/mail/gmail/messages", response_model=list[MailMessageSummary])
def gmail_messages(limit: int = 10):
    try:
        return list_recent_gmail_messages(store, limit)
    except GmailProviderError as provider_error:
        raise HTTPException(status_code=409, detail=str(provider_error)) from provider_error


@app.get("/mail/gmail/messages/{message_id}", response_model=GmailMessageDetail)
def gmail_message_detail(message_id: str):
    try:
        return get_gmail_message_detail(store, message_id)
    except GmailProviderError as provider_error:
        raise HTTPException(status_code=409, detail=str(provider_error)) from provider_error


@app.post("/mail/gmail/create-draft", response_model=MailDraft)
def gmail_create_draft(payload: GmailDraftCreateRequest):
    try:
        return create_gmail_draft(store, payload)
    except GmailProviderError as provider_error:
        raise HTTPException(status_code=409, detail=str(provider_error)) from provider_error


@app.post("/mail/gmail/drafts/{draft_id}/request-send-approval", response_model=MailDraft)
def gmail_request_send_approval(draft_id: str):
    try:
        return request_send_approval(store, draft_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/mail/gmail/drafts/{draft_id}/send-approved", response_model=MailDraft)
def gmail_send_approved(draft_id: str):
    try:
        return send_approved_gmail_draft(store, draft_id)
    except GmailProviderError as provider_error:
        raise HTTPException(status_code=403, detail=str(provider_error)) from provider_error


@app.get("/mail/messages", response_model=list[MailMessageSummary])
def mail_messages():
    return store.list_mail_message_summaries()


@app.post("/mail/messages/import-sample", response_model=list[MailMessageSummary])
def mail_import_sample_messages():
    return import_sample_messages(store)


@app.get("/mail/drafts", response_model=list[MailDraft])
def mail_drafts():
    return store.list_mail_drafts()


@app.post("/mail/drafts", response_model=MailDraft)
def mail_create_draft(payload: MailDraftCreate):
    return create_mail_draft(store, payload)


@app.patch("/mail/drafts/{draft_id}", response_model=MailDraft)
def mail_patch_draft(draft_id: str, payload: MailDraftPatch):
    draft = update_mail_draft(store, draft_id, payload)
    if draft is None:
        raise HTTPException(status_code=404, detail="Mail draft not found")
    return draft


@app.post("/mail/drafts/{draft_id}/request-send-approval", response_model=MailDraft)
def mail_request_send_approval(draft_id: str):
    try:
        return request_send_approval(store, draft_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/mail/drafts/{draft_id}/send-approved", response_model=MailDraft)
def mail_send_approved(draft_id: str):
    try:
        return send_approved_draft(store, draft_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error


@app.get("/admin/tasks", response_model=list[AdminTask])
def admin_tasks():
    return store.list_admin_tasks()


@app.post("/admin/tasks", response_model=AdminTask)
def admin_create_task(payload: AdminTaskCreate):
    return create_mail_admin_task(store, payload)


@app.patch("/admin/tasks/{task_id}", response_model=AdminTask)
def admin_patch_task(task_id: str, payload: AdminTaskPatch):
    task = store.update_admin_task(task_id, payload)
    if task is None:
        raise HTTPException(status_code=404, detail="Admin task not found")
    return task


@app.post("/workflows/mail-admin-review", response_model=MailWorkflowRun)
def workflow_mail_admin_review(payload: MailAdminReviewRequest):
    _enforce_real_data_mode("mail", payload.mode)
    return run_mail_admin_review(store, payload)


@app.get("/ecommerce/ideas", response_model=list[EcommerceProductIdea])
def ecommerce_ideas():
    return store.list_ecommerce_ideas()


@app.post("/ecommerce/ideas", response_model=EcommerceProductIdea)
def ecommerce_create_idea(payload: EcommerceProductIdeaCreate):
    return store.create_ecommerce_idea(payload)


@app.get("/ecommerce/ideas/{idea_id}", response_model=EcommerceProductIdea)
def ecommerce_idea(idea_id: str):
    idea = store.get_ecommerce_idea(idea_id)
    if idea is None:
        raise HTTPException(status_code=404, detail="E-Commerce idea not found")
    return idea


@app.patch("/ecommerce/ideas/{idea_id}", response_model=EcommerceProductIdea)
def ecommerce_patch_idea(idea_id: str, payload: EcommerceProductIdeaPatch):
    idea = store.update_ecommerce_idea(idea_id, payload)
    if idea is None:
        raise HTTPException(status_code=404, detail="E-Commerce idea not found")
    return idea


@app.get("/ecommerce/niches", response_model=list[EcommerceNiche])
def ecommerce_niches():
    return store.list_ecommerce_niches()


@app.post("/ecommerce/niches", response_model=EcommerceNiche)
def ecommerce_create_niche(payload: EcommerceNicheCreate):
    return store.create_ecommerce_niche(payload)


@app.post("/ecommerce/generate-ideas", response_model=list[EcommerceProductIdea])
def ecommerce_generate_ideas(payload: EcommerceOpportunityScanRequest):
    return generate_product_ideas(store, payload)


@app.post("/ecommerce/validate-niche", response_model=EcommerceNiche)
def ecommerce_validate_niche(payload: EcommerceNicheCreate):
    return validate_niche(store, payload)


@app.post("/ecommerce/ideas/{idea_id}/create-concept", response_model=ProductConcept)
def ecommerce_create_concept(idea_id: str):
    try:
        return create_product_concept(store, idea_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/ecommerce/ideas/{idea_id}/draft-listing", response_model=ListingDraft)
def ecommerce_draft_listing(idea_id: str):
    try:
        return draft_listing(store, idea_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/ecommerce/ideas/{idea_id}/pricing-analysis", response_model=PricingAnalysis)
def ecommerce_pricing_analysis(idea_id: str):
    try:
        return create_pricing_analysis(store, idea_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/ecommerce/ideas/{idea_id}/ip-risk-review", response_model=IPRiskReview)
def ecommerce_ip_risk_review(idea_id: str):
    try:
        return run_ip_risk_review(store, idea_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/ecommerce/listing-drafts", response_model=list[ListingDraft])
def ecommerce_listing_drafts():
    return store.list_listing_drafts()


@app.get("/ecommerce/product-concepts", response_model=list[ProductConcept])
def ecommerce_product_concepts():
    return store.list_product_concepts()


@app.get("/ecommerce/pricing-analyses", response_model=list[PricingAnalysis])
def ecommerce_pricing_analyses():
    return store.list_pricing_analyses()


@app.get("/ecommerce/ip-risk-reviews", response_model=list[IPRiskReview])
def ecommerce_ip_risk_reviews():
    return store.list_ip_risk_reviews()


@app.post("/ecommerce/feedback", response_model=EcommerceFeedback)
def ecommerce_create_feedback(payload: EcommerceFeedbackCreate):
    return store.create_ecommerce_feedback(payload)


@app.get("/ecommerce/feedback", response_model=list[EcommerceFeedback])
def ecommerce_feedback():
    return store.list_ecommerce_feedback()


@app.post("/workflows/ecommerce-opportunity-scan", response_model=EcommerceWorkflowRun)
def workflow_ecommerce_opportunity_scan(payload: EcommerceOpportunityScanRequest):
    _enforce_real_data_mode("ecommerce", payload.mode)
    return run_ecommerce_opportunity_scan(store, payload)


@app.get("/providers/openai/status", response_model=OpenAIProviderStatus)
def provider_openai_status():
    return openai_status(store)


@app.get("/providers/openai/keychain-status", response_model=OpenAIKeychainStatus)
def provider_openai_keychain_status():
    return keychain_status()


@app.post("/providers/openai/keychain", response_model=OpenAIKeychainStatus)
def provider_openai_store_key(payload: OpenAIKeychainStoreRequest):
    try:
        status = store_openai_api_key(payload.apiKey)
        refresh_model_provider_statuses(store)
        return status
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.delete("/providers/openai/keychain", response_model=OpenAIKeychainStatus)
def provider_openai_delete_key():
    try:
        status = delete_openai_api_key()
        refresh_model_provider_statuses(store)
        return status
    except RuntimeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@app.post("/providers/openai/test", response_model=OpenAIProviderStatus)
def provider_openai_test():
    return test_openai_provider(store)


@app.patch("/providers/openai/settings", response_model=OpenAIProviderSettings)
def provider_openai_patch_settings(payload: OpenAIProviderSettingsPatch):
    settings = update_openai_settings(store, payload)
    refresh_model_provider_statuses(store)
    return settings


@app.post("/providers/ollama/generate", response_model=OllamaGenerateResponse)
def ollama_generate(payload: OllamaGenerateRequest):
    try:
        result = OllamaClient().generate(
            prompt=payload.prompt,
            model=payload.model,
            system_prompt=payload.systemPrompt,
            timeout_seconds=payload.timeoutSeconds,
        )
        return OllamaGenerateResponse(
            model=result.model,
            output=result.output,
            detail=result.detail,
            durationMs=result.duration_ms,
            promptCharacters=result.prompt_characters,
            outputCharacters=result.output_characters,
        )
    except OllamaError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@app.post("/providers/ollama/benchmark", response_model=OllamaBenchmarkResult)
def ollama_benchmark(payload: OllamaBenchmarkRequest):
    result = OllamaClient().benchmark(payload.model, payload.prompt, payload.timeoutSeconds)
    store.save_model_benchmark_result(result)
    return result


@app.post("/providers/ollama/benchmark-all", response_model=list[OllamaBenchmarkResult])
def ollama_benchmark_all():
    client = OllamaClient()
    health = client.health()
    if not health.available:
        return [
            OllamaBenchmarkResult(
                model="unavailable",
                success=False,
                error=health.detail,
                errorCategory="ollama_not_running",
                recommendation="Start Ollama before running benchmark-all.",
                createdAt=now_iso(),
            )
        ]
    results: list[OllamaBenchmarkResult] = []
    for model in health.models[:4]:
        result = client.benchmark(model.name, "Reply with exactly one short sentence: benchmark ok.", 30)
        store.save_model_benchmark_result(result)
        results.append(result)
    return results


@app.get("/system/database-status", response_model=DatabaseStatusResponse)
def system_database_status():
    return store.get_database_status()


@app.get("/system/production-readiness", response_model=ProductionReadinessStatus)
def system_production_readiness():
    return production_readiness_status(store)


@app.get("/system/export", response_model=SystemExportResponse)
def system_export():
    return store.export_system_data()


@app.post("/system/backup", response_model=BackupResponse)
def system_backup():
    return store.create_backup()


@app.post("/system/reset-local-data", response_model=ResetLocalDataResponse)
def system_reset_local_data(payload: ResetLocalDataRequest):
    if payload.confirmation != "RESET MISSION CONTROL LOCAL DATA":
        raise HTTPException(status_code=400, detail="Invalid confirmation string")
    backup = store.create_backup() if payload.createBackup else None
    store.reset_local_data()
    ensure_runtime_defaults(store)
    ensure_tool_defaults(store)
    return ResetLocalDataResponse(
        success=True,
        backupPath=backup.backupPath if backup else None,
        resetAt=now_iso(),
        warnings=["Defaults were reseeded after reset."],
    )


@app.get("/system/integrity-check", response_model=IntegrityCheckResponse)
def system_integrity_check():
    return store.run_integrity_check()


@app.post("/agents/execute", response_model=AgentExecutionResult)
def agent_execute(payload: AgentExecutionRequest):
    return execute_agent(store, payload)


@app.get("/agents/executions", response_model=list[AgentExecutionResult])
def agent_executions():
    return store.list_agent_executions()


@app.post("/feedback/agent", response_model=AgentFeedback)
def create_agent_feedback(payload: AgentFeedbackCreate):
    return store.create_agent_feedback(payload)


@app.get("/feedback/agent", response_model=list[AgentFeedback])
def list_agent_feedback():
    return store.list_agent_feedback()


@app.post("/feedback/mission", response_model=MissionFeedback)
def create_mission_feedback(payload: MissionFeedbackCreate):
    return store.create_mission_feedback(payload)


@app.get("/feedback/mission", response_model=list[MissionFeedback])
def list_mission_feedback():
    return store.list_mission_feedback()


@app.post("/feedback/lead", response_model=LeadFeedback)
def create_lead_feedback(payload: LeadFeedbackCreate):
    return store.create_lead_feedback(payload)


@app.get("/feedback/lead", response_model=list[LeadFeedback])
def list_lead_feedback():
    return store.list_lead_feedback()


@app.post("/feedback/recommendation", response_model=RecommendationFeedback)
def create_recommendation_feedback(payload: RecommendationFeedbackCreate):
    return store.create_recommendation_feedback(payload)


@app.get("/feedback/recommendation", response_model=list[RecommendationFeedback])
def list_recommendation_feedback():
    return store.list_recommendation_feedback()


@app.post("/feedback/route", response_model=RouteFeedback)
def create_route_feedback(payload: RouteFeedbackCreate):
    return store.create_route_feedback(payload)


@app.get("/feedback/route", response_model=list[RouteFeedback])
def list_route_feedback():
    return store.list_route_feedback()


@app.get("/learning/insights", response_model=list[LearningInsight])
def list_learning_insights():
    return store.list_learning_insights()


@app.post("/learning/insights/generate", response_model=list[LearningInsight])
def learning_insights_generate():
    return generate_learning_insights(store)


@app.get("/learning/scoring-adjustments", response_model=list[ScoringAdjustment])
def list_scoring_adjustments():
    return store.list_scoring_adjustments()


@app.post("/learning/scoring-adjustments/recalculate", response_model=list[ScoringAdjustment])
def scoring_adjustments_recalculate():
    return recalculate_scoring_adjustments(store)


@app.patch("/learning/scoring-adjustments/{adjustment_id}", response_model=ScoringAdjustment)
def patch_scoring_adjustment(adjustment_id: str, payload: ScoringAdjustmentPatch):
    adjustment = store.update_scoring_adjustment(adjustment_id, payload)
    if adjustment is None:
        raise HTTPException(status_code=404, detail="Scoring adjustment not found")
    return adjustment


@app.get("/learning/agent-performance", response_model=list[AgentPerformanceSummary])
def list_agent_performance():
    return store.list_agent_performance_summaries()


@app.post("/learning/agent-performance/recalculate", response_model=list[AgentPerformanceSummary])
def agent_performance_recalculate():
    return recalculate_agent_performance(store)


@app.get("/leads", response_model=list[BusinessLead])
def list_leads():
    return store.list_leads()


@app.post("/leads", response_model=BusinessLead)
def create_lead(payload: BusinessLeadCreate):
    return store.create_lead(payload)


@app.get("/leads/{lead_id}", response_model=BusinessLead)
def get_lead(lead_id: str):
    lead = store.get_lead(lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@app.patch("/leads/{lead_id}", response_model=BusinessLead)
def patch_lead(lead_id: str, payload: BusinessLeadPatch):
    lead = store.update_lead(lead_id, payload)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@app.post("/leads/{lead_id}/digital-presence-audit", response_model=DigitalPresenceAudit)
def lead_digital_presence_audit(lead_id: str):
    try:
        return run_digital_presence_audit(store, lead_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/leads/{lead_id}/audit-website", response_model=WebsiteAudit)
def lead_website_audit(lead_id: str):
    try:
        return audit_website_for_lead(store, lead_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/leads/{lead_id}/no-website-opportunity")
def lead_no_website_opportunity(lead_id: str):
    try:
        return evaluate_no_website(store, lead_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/leads/{lead_id}/generate-offer", response_model=BusinessLead)
def lead_generate_offer(lead_id: str):
    try:
        return generate_offer(store, lead_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/leads/{lead_id}/draft-outreach", response_model=BusinessLead)
def lead_draft_outreach(lead_id: str):
    try:
        return draft_outreach(store, lead_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/leads/{lead_id}/record-outcome", response_model=LeadOutcome)
def lead_record_outcome(lead_id: str, payload: LeadOutcomeCreate):
    try:
        return record_outcome(store, lead_id, payload)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/workflows/local-business-scan")
def local_business_scan():
    return run_local_business_scan(store)


@app.get("/website-audits", response_model=list[WebsiteAudit])
def list_website_audits():
    return store.list_website_audits()


@app.post("/website-audits", response_model=WebsiteAudit)
def create_website_audit(payload: WebsiteAuditCreate):
    audit = audit_website(payload)
    return store.save_website_audit(audit)


@app.get("/website-audits/{audit_id}", response_model=WebsiteAudit)
def get_website_audit(audit_id: str):
    audit = store.get_website_audit(audit_id)
    if audit is None:
        raise HTTPException(status_code=404, detail="Website audit not found")
    return audit


@app.get("/digital-presence-audits", response_model=list[DigitalPresenceAudit])
def list_digital_presence_audits():
    return store.list_digital_presence_audits()


@app.post("/digital-presence-audits", response_model=DigitalPresenceAudit)
def create_digital_presence_audit(payload: DigitalPresenceAudit):
    return store.save_digital_presence_audit(payload)


@app.get("/market-profiles", response_model=list[LocalMarketProfile])
def list_market_profiles():
    return store.list_market_profiles()


@app.post("/market-profiles/generate", response_model=list[LocalMarketProfile])
def generate_profiles():
    return generate_market_profiles(store)


@app.get("/learning-memory", response_model=list[LearningMemory])
def list_learning_memory():
    return store.list_learning_memory()


@app.post("/learning-memory", response_model=LearningMemory)
def create_learning_memory(payload: LearningMemoryCreate):
    now = now_iso()
    memory = LearningMemory(**payload.model_dump(), id=new_id(), createdAt=now, updatedAt=now)
    return store.save_learning_memory(memory)


@app.post("/learning-memory/summarize-lessons", response_model=list[LearningMemory])
def summarize_learning_lessons():
    return summarize_lessons(store)


@app.get("/trends", response_model=list[TrendItem])
def list_trends():
    return store.list_trends()


@app.post("/trends/research")
def trends_research():
    return run_market_trends_research(store)


@app.get("/opportunities", response_model=list[MarketOpportunity])
def list_opportunities():
    return store.list_opportunities()


@app.post("/opportunities/generate-missions", response_model=list[Mission])
def generate_missions_from_opportunities():
    return create_missions_from_opportunities(store)


@app.post("/workflows/market-trends-scan")
def market_trends_scan():
    return run_market_trends_research(store)


@app.post("/workflows/local-business-scout")
def local_business_scout(payload: LeadResearchTaskCreate):
    _enforce_real_data_mode("lead", payload.sourceMode)
    return run_local_business_scout(store, payload)


@app.post("/workflows/florida-business-intelligence-scan")
def florida_business_intelligence_scan(payload: FloridaBusinessScanRequest):
    _enforce_real_data_mode("lead", payload.mode)
    return run_florida_business_scan(store, payload)


def _enforce_real_data_mode(category: str, mode: str) -> None:
    settings = ensure_real_data_settings(store)
    placeholder_modes = {"placeholder", "sample"}
    if mode not in placeholder_modes:
        return
    blocked = settings.mode == "no_placeholder"
    if category == "lead":
        blocked = blocked or not settings.allowPlaceholderLeads
    elif category == "ecommerce":
        blocked = blocked or not settings.allowPlaceholderEcommerceIdeas
    elif category == "mail":
        blocked = blocked or not settings.allowSampleMail
    if blocked:
        raise HTTPException(
            status_code=409,
            detail={
                "error": "real_data_mode_blocked",
                "message": f"Real Data Mode blocks {mode} data for {category} workflows.",
                "code": "placeholder_blocked",
                "recommendedAction": "Enable the relevant sample/placeholder setting or configure a real provider/source.",
            },
        )


def _slack_mapping_for_purpose(purpose: str):
    return next(
        (
            mapping
            for mapping in store.list_slack_channel_mappings()
            if mapping.channelPurpose == purpose and mapping.enabled
        ),
        None,
    )


def _slack_http_error(error: SlackProviderError) -> HTTPException:
    status_code = 400
    if error.code == "not_found":
        status_code = 404
    elif error.code in {"auth_error", "authentication_error"}:
        status_code = 401
    elif error.code == "missing_scope":
        status_code = 403
    elif error.code in {"provider_error", "timeout"}:
        status_code = 502
    elif error.code in {"event_below_threshold", "event_not_mirrored"}:
        status_code = 202
    return HTTPException(
        status_code=status_code,
        detail={
            "error": "slack_error",
            "message": str(error),
            "code": error.code,
            "recommendedAction": "Check Slack setup, token scopes, and channel mappings. Token values are never stored or shown.",
        },
    )
