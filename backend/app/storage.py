from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .database import create_database_backup, initialize_database
from .models import (
    Agent,
    AdminTask,
    AutonomousRoutine,
    AutonomousRoutinePatch,
    AutonomousRunCycle,
    AutonomousRunState,
    BusinessLead,
    BusinessLeadCreate,
    BusinessLeadPatch,
    CostDecision,
    CostGovernanceSettings,
    CostGovernanceSettingsPatch,
    DigitalPresenceAudit,
    AgentRuntimeProfile,
    AgentRuntimeProfileCreate,
    AgentRuntimeProfilePatch,
    AgentFeedback,
    AgentFeedbackCreate,
    AgentExecutionResult,
    AgentArtifact,
    AgentArtifactPatch,
    AgentPerformanceSummary,
    AgentWorkspace,
    AgentWorkspaceEvent,
    Division,
    EcommerceFeedback,
    EcommerceFeedbackCreate,
    EcommerceNiche,
    EcommerceNicheCreate,
    EcommerceProductIdea,
    EcommerceProductIdeaCreate,
    EcommerceProductIdeaPatch,
    EcommerceWorkflowRun,
    LeadOutcome,
    LeadFeedback,
    LeadFeedbackCreate,
    LearningInsight,
    LeadResearchTask,
    LearningMemory,
    LocalMarketProfile,
    MailDraft,
    MailDraftCreate,
    MailDraftPatch,
    MailMessageSummary,
    MailMessageSummaryCreate,
    MailProviderStatus,
    MailWorkflowRun,
    MarketOpportunity,
    Mission,
    MissionCreate,
    MissionFeedback,
    MissionFeedbackCreate,
    MissionPlan,
    MissionStep,
    NoWebsiteOpportunity,
    OllamaBenchmarkResult,
    OpenAIProviderSettings,
    OpenAIProviderSettingsPatch,
    AgentTask,
    ApprovalGate,
    AppSetting,
    BackupResponse,
    DatabaseStatusResponse,
    ExecutionOptimizationRecommendation,
    ExecutionSettings,
    ExecutionSettingsPatch,
    IntegrityCheckResponse,
    IPRiskReview,
    KanbanBoard,
    KanbanBoardCreate,
    KanbanCard,
    KanbanCardCreate,
    KanbanCardPatch,
    ListingDraft,
    LiveOperationsSettings,
    LiveOperationsSettingsPatch,
    OutreachDraft,
    OrchestratorRun,
    PricingAnalysis,
    ProductConcept,
    ModelProvider,
    ModelProviderPatch,
    ModelPricingConfig,
    ModelPricingConfigPatch,
    ModelRoleConfig,
    ModelRoleConfigPatch,
    ModelRouteDecision,
    RecommendationFeedback,
    RecommendationFeedbackCreate,
    ResearchRun,
    RouteFeedback,
    RouteFeedbackCreate,
    SchemaMigrationRecord,
    ScoringAdjustment,
    ScoringAdjustmentPatch,
    SlackChannelMapping,
    SlackChannelMappingCreate,
    SlackChannelMappingPatch,
    SlackCommandRecord,
    SlackMessageRecord,
    SlackProviderStatus,
    SystemExportResponse,
    TrendItem,
    ToolAccessDecision,
    ToolDefinition,
    ToolDefinitionPatch,
    ToolExecutionRecord,
    ToolPermission,
    ToolPermissionPatch,
    RealDataSettings,
    RealDataSettingsPatch,
    UsageLedgerEntry,
    WebsiteAudit,
    WorkflowTemplate,
    WorkflowRun,
    EndToEndWorkflowRun,
    MailDraftTask,
    AdminTaskCreate,
    AdminTaskPatch,
)
from .utils import now_iso, new_id


class SQLiteStore:
    def __init__(self, db_path: Path) -> None:
        init_result = initialize_database(db_path)
        self.db_path = init_result.db_path
        self.schema_version = init_result.schema_version
        self._applied_migrations = init_result.applied_migrations
        self._pending_migrations = init_result.pending_migrations
        self._startup_warnings = init_result.warnings
        self._last_initialized_at = init_result.last_initialized_at

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(str(self.db_path), timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 30000")
        return connection

    def list_agents(self) -> List[Agent]:
        return [Agent(**json.loads(row["payload"])) for row in self._list_rows("agents")]

    def save_agent(self, agent: Agent) -> Agent:
        self._insert_payload("agents", agent.id, agent.model_dump(), agent.lastActivity, replace=True)
        return agent

    def save_agents(self, agents: List[Agent]) -> None:
        for agent in agents:
            self.save_agent(agent)

    def list_missions(self) -> List[Mission]:
        rows = self._list_rows("missions")
        return [Mission(**json.loads(row["payload"])) for row in rows]

    def create_mission(self, mission_input: MissionCreate) -> Mission:
        now = now_iso()
        mission = Mission(
            **mission_input.model_dump(),
            id=new_id(),
            status="needs approval" if mission_input.requiresApproval else "queued",
            createdAt=now,
            updatedAt=now,
        )
        self._insert_payload("missions", mission.id, mission.model_dump(), now)
        return mission

    def list_leads(self) -> List[BusinessLead]:
        rows = self._list_rows("leads")
        return [BusinessLead(**json.loads(row["payload"])) for row in rows]

    def get_lead(self, lead_id: str) -> BusinessLead | None:
        row = self._get_row("leads", lead_id)
        return BusinessLead(**json.loads(row["payload"])) if row else None

    def create_lead(self, lead_input: BusinessLeadCreate) -> BusinessLead:
        now = now_iso()
        data = lead_input.model_dump()
        if not data.get("location"):
            data["location"] = data.get("locationLabel") or f"{data.get('city', 'Unknown')}, {data.get('state', 'FL')}"
        if not data.get("locationLabel"):
            data["locationLabel"] = data["location"]
        lead = BusinessLead(**data, id=new_id(), createdAt=now, updatedAt=now)
        self._insert_payload("leads", lead.id, lead.model_dump(), now)
        if lead.outreachDraft is not None:
            self.save_outreach_draft(lead.outreachDraft)
        return lead

    def update_lead(self, lead_id: str, patch: BusinessLeadPatch | dict) -> BusinessLead | None:
        current = self.get_lead(lead_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        updated = BusinessLead(**data)
        self._insert_payload("leads", updated.id, updated.model_dump(), updated.createdAt, replace=True)
        if updated.outreachDraft is not None:
            self.save_outreach_draft(updated.outreachDraft)
        return updated

    def save_leads(self, leads: List[BusinessLead]) -> None:
        for lead in leads:
            self._insert_payload("leads", lead.id, lead.model_dump(), lead.createdAt, replace=True)
            if lead.outreachDraft is not None:
                self.save_outreach_draft(lead.outreachDraft)

    def save_workflow_run(self, workflow_run: WorkflowRun) -> WorkflowRun:
        self._insert_payload("workflow_runs", workflow_run.id, workflow_run.model_dump(), workflow_run.createdAt)
        for log in workflow_run.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return workflow_run

    def list_workflow_runs(self) -> List[WorkflowRun]:
        return [WorkflowRun(**json.loads(row["payload"])) for row in self._list_rows("workflow_runs")]

    def save_agent_workspace(self, workspace: AgentWorkspace) -> AgentWorkspace:
        self._insert_payload("agent_workspaces", workspace.id, workspace.model_dump(), workspace.lastActivityAt, replace=True)
        return workspace

    def list_agent_workspaces(self) -> List[AgentWorkspace]:
        return [AgentWorkspace(**json.loads(row["payload"])) for row in self._list_rows("agent_workspaces")]

    def get_agent_workspace(self, agent_name: str) -> AgentWorkspace | None:
        workspace_id = _workspace_id(agent_name)
        row = self._get_row("agent_workspaces", workspace_id)
        return AgentWorkspace(**json.loads(row["payload"])) if row else None

    def save_agent_workspace_event(self, event: AgentWorkspaceEvent) -> AgentWorkspaceEvent:
        self._insert_payload("agent_workspace_events", event.id, event.model_dump(), event.createdAt, replace=True)
        return event

    def list_agent_workspace_events(self, agent_name: str | None = None) -> List[AgentWorkspaceEvent]:
        events = [AgentWorkspaceEvent(**json.loads(row["payload"])) for row in self._list_rows("agent_workspace_events")]
        return [event for event in events if event.agentName == agent_name] if agent_name else events

    def save_agent_artifact(self, artifact: AgentArtifact) -> AgentArtifact:
        self._insert_payload("agent_artifacts", artifact.id, artifact.model_dump(), artifact.createdAt, replace=True)
        return artifact

    def list_agent_artifacts(self) -> List[AgentArtifact]:
        return [AgentArtifact(**json.loads(row["payload"])) for row in self._list_rows("agent_artifacts")]

    def get_agent_artifact(self, artifact_id: str) -> AgentArtifact | None:
        row = self._get_row("agent_artifacts", artifact_id)
        return AgentArtifact(**json.loads(row["payload"])) if row else None

    def update_agent_artifact(self, artifact_id: str, patch: AgentArtifactPatch | dict) -> AgentArtifact | None:
        current = self.get_agent_artifact(artifact_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_unset=True)
        data = current.model_dump()
        data.update({key: value for key, value in patch_data.items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_agent_artifact(AgentArtifact(**data))

    def save_workflow_template(self, template: WorkflowTemplate) -> WorkflowTemplate:
        self._insert_payload("workflow_templates", template.id, template.model_dump(), template.createdAt, replace=True)
        return template

    def list_workflow_templates(self) -> List[WorkflowTemplate]:
        return [WorkflowTemplate(**json.loads(row["payload"])) for row in self._list_rows("workflow_templates")]

    def get_workflow_template(self, template_id: str) -> WorkflowTemplate | None:
        row = self._get_row("workflow_templates", template_id)
        return WorkflowTemplate(**json.loads(row["payload"])) if row else None

    def save_end_to_end_workflow_run(self, run: EndToEndWorkflowRun) -> EndToEndWorkflowRun:
        self._insert_payload("end_to_end_workflow_runs", run.id, run.model_dump(), run.startedAt, replace=True)
        return run

    def list_end_to_end_workflow_runs(self) -> List[EndToEndWorkflowRun]:
        return [EndToEndWorkflowRun(**json.loads(row["payload"])) for row in self._list_rows("end_to_end_workflow_runs")]

    def get_end_to_end_workflow_run(self, run_id: str) -> EndToEndWorkflowRun | None:
        row = self._get_row("end_to_end_workflow_runs", run_id)
        return EndToEndWorkflowRun(**json.loads(row["payload"])) if row else None

    def list_activity_logs(self) -> List[Dict[str, Any]]:
        return [json.loads(row["payload"]) for row in self._list_rows("activity_logs")]

    def list_trends(self) -> List[TrendItem]:
        rows = self._list_rows("trend_items")
        return [TrendItem(**json.loads(row["payload"])) for row in rows]

    def save_trends(self, trends: List[TrendItem]) -> None:
        for trend in trends:
            self._insert_payload("trend_items", trend.id, trend.model_dump(), trend.fetchedAt, replace=True)

    def list_opportunities(self) -> List[MarketOpportunity]:
        rows = self._list_rows("opportunities")
        return [MarketOpportunity(**json.loads(row["payload"])) for row in rows]

    def save_opportunities(self, opportunities: List[MarketOpportunity]) -> None:
        for opportunity in opportunities:
            self._insert_payload(
                "opportunities",
                opportunity.id,
                opportunity.model_dump(),
                opportunity.createdAt,
                replace=True,
            )

    def save_research_run(self, research_run: ResearchRun) -> ResearchRun:
        self._insert_payload("research_runs", research_run.id, research_run.model_dump(), research_run.createdAt)
        for log in research_run.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return research_run

    def list_research_runs(self) -> List[ResearchRun]:
        return [ResearchRun(**json.loads(row["payload"])) for row in self._list_rows("research_runs")]

    def save_lead_research_task(self, task: LeadResearchTask) -> LeadResearchTask:
        self._insert_payload("lead_research_tasks", task.id, task.model_dump(), task.createdAt)
        for log in task.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return task

    def list_lead_research_tasks(self) -> List[LeadResearchTask]:
        return [LeadResearchTask(**json.loads(row["payload"])) for row in self._list_rows("lead_research_tasks")]

    def save_website_audit(self, audit: WebsiteAudit) -> WebsiteAudit:
        self._insert_payload("website_audits", audit.id, audit.model_dump(), audit.createdAt, replace=True)
        return audit

    def list_website_audits(self) -> List[WebsiteAudit]:
        return [WebsiteAudit(**json.loads(row["payload"])) for row in self._list_rows("website_audits")]

    def get_website_audit(self, audit_id: str) -> WebsiteAudit | None:
        row = self._get_row("website_audits", audit_id)
        return WebsiteAudit(**json.loads(row["payload"])) if row else None

    def save_digital_presence_audit(self, audit: DigitalPresenceAudit) -> DigitalPresenceAudit:
        self._insert_payload("digital_presence_audits", audit.id, audit.model_dump(), audit.createdAt, replace=True)
        return audit

    def list_digital_presence_audits(self) -> List[DigitalPresenceAudit]:
        return [DigitalPresenceAudit(**json.loads(row["payload"])) for row in self._list_rows("digital_presence_audits")]

    def save_no_website_opportunity(self, opportunity: NoWebsiteOpportunity) -> NoWebsiteOpportunity:
        self._insert_payload(
            "no_website_opportunities",
            opportunity.id,
            opportunity.model_dump(),
            opportunity.createdAt,
            replace=True,
        )
        return opportunity

    def list_no_website_opportunities(self) -> List[NoWebsiteOpportunity]:
        return [
            NoWebsiteOpportunity(**json.loads(row["payload"]))
            for row in self._list_rows("no_website_opportunities")
        ]

    def save_market_profile(self, profile: LocalMarketProfile) -> LocalMarketProfile:
        self._insert_payload("market_profiles", profile.id, profile.model_dump(), profile.updatedAt, replace=True)
        return profile

    def list_market_profiles(self) -> List[LocalMarketProfile]:
        return [LocalMarketProfile(**json.loads(row["payload"])) for row in self._list_rows("market_profiles")]

    def save_learning_memory(self, memory: LearningMemory) -> LearningMemory:
        self._insert_payload("learning_memory", memory.id, memory.model_dump(), memory.createdAt, replace=True)
        return memory

    def list_learning_memory(self) -> List[LearningMemory]:
        return [LearningMemory(**json.loads(row["payload"])) for row in self._list_rows("learning_memory")]

    def save_lead_outcome(self, outcome: LeadOutcome) -> LeadOutcome:
        self._insert_payload("lead_outcomes", outcome.id, outcome.model_dump(), outcome.createdAt, replace=True)
        return outcome

    def list_lead_outcomes(self) -> List[LeadOutcome]:
        return [LeadOutcome(**json.loads(row["payload"])) for row in self._list_rows("lead_outcomes")]

    def save_mission_plan(self, plan: MissionPlan) -> MissionPlan:
        self._insert_payload("mission_plans", plan.id, plan.model_dump(), plan.createdAt, replace=True)
        return plan

    def list_mission_plans(self) -> List[MissionPlan]:
        return [MissionPlan(**json.loads(row["payload"])) for row in self._list_rows("mission_plans")]

    def get_mission_plan(self, plan_id: str) -> MissionPlan | None:
        row = self._get_row("mission_plans", plan_id)
        return MissionPlan(**json.loads(row["payload"])) if row else None

    def save_mission_step(self, step: MissionStep) -> MissionStep:
        self._insert_payload("mission_steps", step.id, step.model_dump(), step.createdAt, replace=True)
        return step

    def list_mission_steps(self, plan_id: str | None = None) -> List[MissionStep]:
        steps = [MissionStep(**json.loads(row["payload"])) for row in self._list_rows("mission_steps")]
        if plan_id is not None:
            steps = [step for step in steps if step.missionPlanId == plan_id]
        return sorted(steps, key=lambda step: step.stepNumber)

    def get_mission_step(self, step_id: str) -> MissionStep | None:
        row = self._get_row("mission_steps", step_id)
        return MissionStep(**json.loads(row["payload"])) if row else None

    def save_approval_gate(self, gate: ApprovalGate) -> ApprovalGate:
        self._insert_payload("approval_gates", gate.id, gate.model_dump(), gate.createdAt, replace=True)
        return gate

    def list_approval_gates(self) -> List[ApprovalGate]:
        return [ApprovalGate(**json.loads(row["payload"])) for row in self._list_rows("approval_gates")]

    def get_approval_gate(self, gate_id: str) -> ApprovalGate | None:
        row = self._get_row("approval_gates", gate_id)
        return ApprovalGate(**json.loads(row["payload"])) if row else None

    def save_agent_task(self, task: AgentTask) -> AgentTask:
        self._insert_payload("agent_tasks", task.id, task.model_dump(), task.createdAt, replace=True)
        return task

    def list_agent_tasks(self, plan_id: str | None = None) -> List[AgentTask]:
        tasks = [AgentTask(**json.loads(row["payload"])) for row in self._list_rows("agent_tasks")]
        if plan_id is not None:
            tasks = [task for task in tasks if task.missionPlanId == plan_id]
        return tasks

    def save_agent_execution(self, execution: AgentExecutionResult) -> AgentExecutionResult:
        self._insert_payload("agent_executions", execution.id, execution.model_dump(), execution.startedAt, replace=True)
        return execution

    def list_agent_executions(self) -> List[AgentExecutionResult]:
        return [AgentExecutionResult(**json.loads(row["payload"])) for row in self._list_rows("agent_executions")]

    def get_agent_execution(self, execution_id: str) -> AgentExecutionResult | None:
        row = self._get_row("agent_executions", execution_id)
        return AgentExecutionResult(**json.loads(row["payload"])) if row else None

    def save_orchestrator_run(self, run: OrchestratorRun) -> OrchestratorRun:
        self._insert_payload("orchestrator_runs", run.id, run.model_dump(), run.startedAt, replace=True)
        for log in run.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp, replace=True)
        return run

    def list_orchestrator_runs(self) -> List[OrchestratorRun]:
        return [OrchestratorRun(**json.loads(row["payload"])) for row in self._list_rows("orchestrator_runs")]

    def save_division(self, division: Division) -> Division:
        self._insert_payload("divisions", division.id, division.model_dump(), division.createdAt, replace=True)
        return division

    def list_divisions(self) -> List[Division]:
        return [Division(**json.loads(row["payload"])) for row in self._list_rows("divisions")]

    def create_runtime_profile(self, payload: AgentRuntimeProfileCreate) -> AgentRuntimeProfile:
        now = now_iso()
        profile = AgentRuntimeProfile(**payload.model_dump(), id=new_id(), createdAt=now, updatedAt=now)
        self.save_runtime_profile(profile)
        return profile

    def save_runtime_profile(self, profile: AgentRuntimeProfile) -> AgentRuntimeProfile:
        self._insert_payload("agent_runtime_profiles", profile.id, profile.model_dump(), profile.createdAt, replace=True)
        return profile

    def list_runtime_profiles(self) -> List[AgentRuntimeProfile]:
        return [AgentRuntimeProfile(**json.loads(row["payload"])) for row in self._list_rows("agent_runtime_profiles")]

    def get_runtime_profile(self, profile_id: str) -> AgentRuntimeProfile | None:
        row = self._get_row("agent_runtime_profiles", profile_id)
        return AgentRuntimeProfile(**json.loads(row["payload"])) if row else None

    def update_runtime_profile(self, profile_id: str, patch: AgentRuntimeProfilePatch) -> AgentRuntimeProfile | None:
        current = self.get_runtime_profile(profile_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        data["updatedAt"] = now_iso()
        return self.save_runtime_profile(AgentRuntimeProfile(**data))

    def save_model_provider(self, provider: ModelProvider) -> ModelProvider:
        self._insert_payload("model_providers", provider.id, provider.model_dump(), provider.id, replace=True)
        return provider

    def list_model_providers(self) -> List[ModelProvider]:
        return [ModelProvider(**json.loads(row["payload"])) for row in self._list_rows("model_providers")]

    def get_model_provider(self, provider_id: str) -> ModelProvider | None:
        row = self._get_row("model_providers", provider_id)
        return ModelProvider(**json.loads(row["payload"])) if row else None

    def update_model_provider(self, provider_id: str, patch: ModelProviderPatch) -> ModelProvider | None:
        current = self.get_model_provider(provider_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        return self.save_model_provider(ModelProvider(**data))

    def save_tool_definition(self, tool: ToolDefinition) -> ToolDefinition:
        self._insert_payload("tool_definitions", tool.id, tool.model_dump(), tool.createdAt, replace=True)
        return tool

    def list_tool_definitions(self) -> List[ToolDefinition]:
        return [ToolDefinition(**json.loads(row["payload"])) for row in self._list_rows("tool_definitions")]

    def get_tool_definition(self, tool_id: str) -> ToolDefinition | None:
        row = self._get_row("tool_definitions", tool_id)
        return ToolDefinition(**json.loads(row["payload"])) if row else None

    def update_tool_definition(self, tool_id: str, patch: ToolDefinitionPatch) -> ToolDefinition | None:
        current = self.get_tool_definition(tool_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        data["updatedAt"] = now_iso()
        return self.save_tool_definition(ToolDefinition(**data))

    def save_tool_permission(self, permission: ToolPermission) -> ToolPermission:
        self._insert_payload("tool_permissions", permission.id, permission.model_dump(), permission.createdAt, replace=True)
        return permission

    def list_tool_permissions(self) -> List[ToolPermission]:
        return [ToolPermission(**json.loads(row["payload"])) for row in self._list_rows("tool_permissions")]

    def get_tool_permission(self, permission_id: str) -> ToolPermission | None:
        row = self._get_row("tool_permissions", permission_id)
        return ToolPermission(**json.loads(row["payload"])) if row else None

    def update_tool_permission(self, permission_id: str, patch: ToolPermissionPatch) -> ToolPermission | None:
        current = self.get_tool_permission(permission_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        data["updatedAt"] = now_iso()
        return self.save_tool_permission(ToolPermission(**data))

    def get_openai_settings(self) -> OpenAIProviderSettings | None:
        row = self._get_row("openai_provider_settings", "default")
        return OpenAIProviderSettings(**json.loads(row["payload"])) if row else None

    def save_openai_settings(self, settings: OpenAIProviderSettings) -> OpenAIProviderSettings:
        self._insert_payload("openai_provider_settings", settings.id, settings.model_dump(), settings.updatedAt, replace=True)
        return settings

    def update_openai_settings(self, patch: OpenAIProviderSettingsPatch | dict) -> OpenAIProviderSettings:
        current = self.get_openai_settings() or OpenAIProviderSettings(updatedAt=now_iso())
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        return self.save_openai_settings(OpenAIProviderSettings(**data))

    def save_model_role_config(self, config: ModelRoleConfig) -> ModelRoleConfig:
        self._insert_payload("model_role_configs", config.id, config.model_dump(), config.updatedAt, replace=True)
        return config

    def list_model_role_configs(self) -> List[ModelRoleConfig]:
        return [ModelRoleConfig(**json.loads(row["payload"])) for row in self._list_rows("model_role_configs")]

    def get_model_role_config(self, config_id: str) -> ModelRoleConfig | None:
        row = self._get_row("model_role_configs", config_id)
        return ModelRoleConfig(**json.loads(row["payload"])) if row else None

    def update_model_role_config(self, config_id: str, patch: ModelRoleConfigPatch) -> ModelRoleConfig | None:
        current = self.get_model_role_config(config_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update({key: value for key, value in patch.model_dump(exclude_unset=True).items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_model_role_config(ModelRoleConfig(**data))

    def get_cost_settings(self) -> CostGovernanceSettings | None:
        row = self._get_row("cost_governance_settings", "default")
        return CostGovernanceSettings(**json.loads(row["payload"])) if row else None

    def save_cost_settings(self, settings: CostGovernanceSettings) -> CostGovernanceSettings:
        self._insert_payload("cost_governance_settings", settings.id, settings.model_dump(), settings.updatedAt, replace=True)
        return settings

    def update_cost_settings(self, patch: CostGovernanceSettingsPatch) -> CostGovernanceSettings:
        current = self.get_cost_settings() or CostGovernanceSettings(updatedAt=now_iso())
        data = current.model_dump()
        data.update({key: value for key, value in patch.model_dump(exclude_unset=True).items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_cost_settings(CostGovernanceSettings(**data))

    def save_usage_ledger_entry(self, entry: UsageLedgerEntry) -> UsageLedgerEntry:
        self._insert_payload("usage_ledger", entry.id, entry.model_dump(), entry.createdAt, replace=True)
        return entry

    def list_usage_ledger(self) -> List[UsageLedgerEntry]:
        return [UsageLedgerEntry(**json.loads(row["payload"])) for row in self._list_rows("usage_ledger")]

    def save_cost_decision(self, decision: CostDecision) -> CostDecision:
        self._insert_payload("cost_decisions", decision.id, decision.model_dump(), decision.createdAt, replace=True)
        return decision

    def list_cost_decisions(self) -> List[CostDecision]:
        return [CostDecision(**json.loads(row["payload"])) for row in self._list_rows("cost_decisions")]

    def reset_usage_ledger(self) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM usage_ledger")
            connection.execute("DELETE FROM cost_decisions")

    def save_model_pricing_config(self, config: ModelPricingConfig) -> ModelPricingConfig:
        self._insert_payload("model_pricing_configs", config.id, config.model_dump(), config.updatedAt, replace=True)
        return config

    def list_model_pricing_configs(self) -> List[ModelPricingConfig]:
        return [ModelPricingConfig(**json.loads(row["payload"])) for row in self._list_rows("model_pricing_configs")]

    def update_model_pricing_config(self, config_id: str, patch: ModelPricingConfigPatch) -> ModelPricingConfig | None:
        row = self._get_row("model_pricing_configs", config_id)
        if row is None:
            return None
        data = json.loads(row["payload"])
        data.update({key: value for key, value in patch.model_dump(exclude_unset=True).items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_model_pricing_config(ModelPricingConfig(**data))

    def get_real_data_settings(self) -> RealDataSettings | None:
        row = self._get_row("real_data_settings", "default")
        return RealDataSettings(**json.loads(row["payload"])) if row else None

    def save_real_data_settings(self, settings: RealDataSettings) -> RealDataSettings:
        self._insert_payload("real_data_settings", settings.id, settings.model_dump(), settings.updatedAt, replace=True)
        return settings

    def update_real_data_settings(self, patch: RealDataSettingsPatch) -> RealDataSettings:
        current = self.get_real_data_settings() or RealDataSettings(updatedAt=now_iso())
        data = current.model_dump()
        data.update({key: value for key, value in patch.model_dump(exclude_unset=True).items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_real_data_settings(RealDataSettings(**data))

    def get_live_operations_settings(self) -> LiveOperationsSettings | None:
        row = self._get_row("live_operations_settings", "default")
        return LiveOperationsSettings(**json.loads(row["payload"])) if row else None

    def save_live_operations_settings(self, settings: LiveOperationsSettings) -> LiveOperationsSettings:
        self._insert_payload("live_operations_settings", settings.id, settings.model_dump(), settings.updatedAt, replace=True)
        return settings

    def update_live_operations_settings(self, patch: LiveOperationsSettingsPatch | dict) -> LiveOperationsSettings:
        current = self.get_live_operations_settings() or LiveOperationsSettings(updatedAt=now_iso())
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_unset=True)
        data = current.model_dump()
        data.update({key: value for key, value in patch_data.items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_live_operations_settings(LiveOperationsSettings(**data))

    def get_autonomous_run_state(self) -> AutonomousRunState | None:
        row = self._get_row("autonomous_run_state", "default")
        return AutonomousRunState(**json.loads(row["payload"])) if row else None

    def save_autonomous_run_state(self, state: AutonomousRunState) -> AutonomousRunState:
        self._insert_payload("autonomous_run_state", state.id, state.model_dump(), state.startedAt or now_iso(), replace=True)
        return state

    def save_autonomous_cycle(self, cycle: AutonomousRunCycle) -> AutonomousRunCycle:
        self._insert_payload("autonomous_run_cycles", cycle.id, cycle.model_dump(), cycle.startedAt, replace=True)
        return cycle

    def list_autonomous_cycles(self) -> List[AutonomousRunCycle]:
        return [AutonomousRunCycle(**json.loads(row["payload"])) for row in self._list_rows("autonomous_run_cycles")]

    def save_autonomous_routine(self, routine: AutonomousRoutine) -> AutonomousRoutine:
        self._insert_payload("autonomous_routines", routine.id, routine.model_dump(), routine.id, replace=True)
        return routine

    def list_autonomous_routines(self) -> List[AutonomousRoutine]:
        return [AutonomousRoutine(**json.loads(row["payload"])) for row in self._list_rows("autonomous_routines")]

    def get_autonomous_routine(self, routine_id: str) -> AutonomousRoutine | None:
        row = self._get_row("autonomous_routines", routine_id)
        return AutonomousRoutine(**json.loads(row["payload"])) if row else None

    def update_autonomous_routine(self, routine_id: str, patch: AutonomousRoutinePatch) -> AutonomousRoutine | None:
        current = self.get_autonomous_routine(routine_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        return self.save_autonomous_routine(AutonomousRoutine(**data))

    def save_mail_draft_task(self, task: MailDraftTask) -> MailDraftTask:
        self._insert_payload("mail_draft_tasks", task.id, task.model_dump(), task.createdAt, replace=True)
        return task

    def list_mail_draft_tasks(self) -> List[MailDraftTask]:
        return [MailDraftTask(**json.loads(row["payload"])) for row in self._list_rows("mail_draft_tasks")]

    def get_mail_provider_status(self) -> MailProviderStatus | None:
        row = self._get_row("mail_provider_status", "default")
        return MailProviderStatus(**json.loads(row["payload"])) if row else None

    def save_mail_provider_status(self, status: MailProviderStatus) -> MailProviderStatus:
        self._insert_payload("mail_provider_status", status.id, status.model_dump(), status.lastCheckedAt, replace=True)
        return status

    def create_mail_message_summary(self, payload: MailMessageSummaryCreate | dict) -> MailMessageSummary:
        now = now_iso()
        data = payload if isinstance(payload, dict) else payload.model_dump()
        message = MailMessageSummary(**data, id=new_id(), createdAt=now, updatedAt=now)
        self._insert_payload("mail_message_summaries", message.id, message.model_dump(), message.createdAt, replace=True)
        return message

    def save_mail_message_summary(self, message: MailMessageSummary) -> MailMessageSummary:
        self._insert_payload("mail_message_summaries", message.id, message.model_dump(), message.createdAt, replace=True)
        return message

    def list_mail_message_summaries(self) -> List[MailMessageSummary]:
        return [MailMessageSummary(**json.loads(row["payload"])) for row in self._list_rows("mail_message_summaries")]

    def get_mail_message_summary(self, message_id: str) -> MailMessageSummary | None:
        row = self._get_row("mail_message_summaries", message_id)
        return MailMessageSummary(**json.loads(row["payload"])) if row else None

    def create_mail_draft(self, payload: MailDraftCreate | dict) -> MailDraft:
        now = now_iso()
        data = payload if isinstance(payload, dict) else payload.model_dump()
        draft = MailDraft(**data, id=new_id(), createdAt=now, updatedAt=now)
        self._insert_payload("mail_drafts", draft.id, draft.model_dump(), draft.createdAt, replace=True)
        return draft

    def save_mail_draft(self, draft: MailDraft) -> MailDraft:
        self._insert_payload("mail_drafts", draft.id, draft.model_dump(), draft.createdAt, replace=True)
        return draft

    def list_mail_drafts(self) -> List[MailDraft]:
        return [MailDraft(**json.loads(row["payload"])) for row in self._list_rows("mail_drafts")]

    def get_mail_draft(self, draft_id: str) -> MailDraft | None:
        row = self._get_row("mail_drafts", draft_id)
        return MailDraft(**json.loads(row["payload"])) if row else None

    def update_mail_draft(self, draft_id: str, patch: MailDraftPatch | dict) -> MailDraft | None:
        current = self.get_mail_draft(draft_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        return self.save_mail_draft(MailDraft(**data))

    def save_mail_workflow_run(self, run: MailWorkflowRun) -> MailWorkflowRun:
        self._insert_payload("mail_workflow_runs", run.id, run.model_dump(), run.createdAt, replace=True)
        return run

    def list_mail_workflow_runs(self) -> List[MailWorkflowRun]:
        return [MailWorkflowRun(**json.loads(row["payload"])) for row in self._list_rows("mail_workflow_runs")]

    def save_admin_task(self, task: AdminTask) -> AdminTask:
        self._insert_payload("admin_tasks", task.id, task.model_dump(), task.createdAt, replace=True)
        return task

    def create_admin_task(self, payload: AdminTaskCreate | dict) -> AdminTask:
        now = now_iso()
        data = payload if isinstance(payload, dict) else payload.model_dump()
        task = AdminTask(**data, id=new_id(), createdAt=now, updatedAt=now)
        return self.save_admin_task(task)

    def list_admin_tasks(self) -> List[AdminTask]:
        return [AdminTask(**json.loads(row["payload"])) for row in self._list_rows("admin_tasks")]

    def get_admin_task(self, task_id: str) -> AdminTask | None:
        row = self._get_row("admin_tasks", task_id)
        return AdminTask(**json.loads(row["payload"])) if row else None

    def update_admin_task(self, task_id: str, patch: AdminTaskPatch | dict) -> AdminTask | None:
        current = self.get_admin_task(task_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        return self.save_admin_task(AdminTask(**data))

    def create_ecommerce_idea(self, payload: EcommerceProductIdeaCreate | dict) -> EcommerceProductIdea:
        now = now_iso()
        data = payload if isinstance(payload, dict) else payload.model_dump()
        idea = EcommerceProductIdea(**data, id=new_id(), createdAt=now, updatedAt=now)
        return self.save_ecommerce_idea(idea)

    def save_ecommerce_idea(self, idea: EcommerceProductIdea) -> EcommerceProductIdea:
        self._insert_payload("ecommerce_product_ideas", idea.id, idea.model_dump(), idea.createdAt, replace=True)
        return idea

    def list_ecommerce_ideas(self) -> List[EcommerceProductIdea]:
        return [EcommerceProductIdea(**json.loads(row["payload"])) for row in self._list_rows("ecommerce_product_ideas")]

    def get_ecommerce_idea(self, idea_id: str) -> EcommerceProductIdea | None:
        row = self._get_row("ecommerce_product_ideas", idea_id)
        return EcommerceProductIdea(**json.loads(row["payload"])) if row else None

    def update_ecommerce_idea(self, idea_id: str, patch: EcommerceProductIdeaPatch | dict) -> EcommerceProductIdea | None:
        current = self.get_ecommerce_idea(idea_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        return self.save_ecommerce_idea(EcommerceProductIdea(**data))

    def create_ecommerce_niche(self, payload: EcommerceNicheCreate | dict) -> EcommerceNiche:
        now = now_iso()
        data = payload if isinstance(payload, dict) else payload.model_dump()
        niche = EcommerceNiche(**data, id=new_id(), createdAt=now, updatedAt=now)
        return self.save_ecommerce_niche(niche)

    def save_ecommerce_niche(self, niche: EcommerceNiche) -> EcommerceNiche:
        self._insert_payload("ecommerce_niches", niche.id, niche.model_dump(), niche.createdAt, replace=True)
        return niche

    def list_ecommerce_niches(self) -> List[EcommerceNiche]:
        return [EcommerceNiche(**json.loads(row["payload"])) for row in self._list_rows("ecommerce_niches")]

    def save_product_concept(self, concept: ProductConcept) -> ProductConcept:
        self._insert_payload("product_concepts", concept.id, concept.model_dump(), concept.createdAt, replace=True)
        return concept

    def list_product_concepts(self) -> List[ProductConcept]:
        return [ProductConcept(**json.loads(row["payload"])) for row in self._list_rows("product_concepts")]

    def save_listing_draft(self, draft: ListingDraft) -> ListingDraft:
        self._insert_payload("listing_drafts", draft.id, draft.model_dump(), draft.createdAt, replace=True)
        return draft

    def list_listing_drafts(self) -> List[ListingDraft]:
        return [ListingDraft(**json.loads(row["payload"])) for row in self._list_rows("listing_drafts")]

    def save_pricing_analysis(self, analysis: PricingAnalysis) -> PricingAnalysis:
        self._insert_payload("pricing_analyses", analysis.id, analysis.model_dump(), analysis.createdAt, replace=True)
        return analysis

    def list_pricing_analyses(self) -> List[PricingAnalysis]:
        return [PricingAnalysis(**json.loads(row["payload"])) for row in self._list_rows("pricing_analyses")]

    def save_ip_risk_review(self, review: IPRiskReview) -> IPRiskReview:
        self._insert_payload("ip_risk_reviews", review.id, review.model_dump(), review.createdAt, replace=True)
        return review

    def list_ip_risk_reviews(self) -> List[IPRiskReview]:
        return [IPRiskReview(**json.loads(row["payload"])) for row in self._list_rows("ip_risk_reviews")]

    def save_ecommerce_workflow_run(self, run: EcommerceWorkflowRun) -> EcommerceWorkflowRun:
        self._insert_payload("ecommerce_workflow_runs", run.id, run.model_dump(), run.createdAt, replace=True)
        return run

    def list_ecommerce_workflow_runs(self) -> List[EcommerceWorkflowRun]:
        return [EcommerceWorkflowRun(**json.loads(row["payload"])) for row in self._list_rows("ecommerce_workflow_runs")]

    def create_ecommerce_feedback(self, payload: EcommerceFeedbackCreate) -> EcommerceFeedback:
        feedback = EcommerceFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("ecommerce_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_ecommerce_feedback(self) -> List[EcommerceFeedback]:
        return [EcommerceFeedback(**json.loads(row["payload"])) for row in self._list_rows("ecommerce_feedback")]

    def save_tool_execution(self, execution: ToolExecutionRecord) -> ToolExecutionRecord:
        self._insert_payload("tool_executions", execution.id, execution.model_dump(), execution.startedAt, replace=True)
        return execution

    def list_tool_executions(self) -> List[ToolExecutionRecord]:
        return [ToolExecutionRecord(**json.loads(row["payload"])) for row in self._list_rows("tool_executions")]

    def save_tool_access_decision(self, decision: ToolAccessDecision) -> ToolAccessDecision:
        self._insert_payload("tool_access_decisions", decision.id, decision.model_dump(), decision.createdAt, replace=True)
        return decision

    def list_tool_access_decisions(self) -> List[ToolAccessDecision]:
        return [ToolAccessDecision(**json.loads(row["payload"])) for row in self._list_rows("tool_access_decisions")]

    def save_slack_provider_status(self, status: SlackProviderStatus) -> SlackProviderStatus:
        self._insert_payload("slack_provider_status", status.id, status.model_dump(), status.lastCheckedAt, replace=True)
        return status

    def get_slack_provider_status(self) -> SlackProviderStatus | None:
        row = self._get_row("slack_provider_status", "default")
        return SlackProviderStatus(**json.loads(row["payload"])) if row else None

    def save_slack_channel_mapping(self, mapping: SlackChannelMapping) -> SlackChannelMapping:
        self._insert_payload("slack_channel_mappings", mapping.id, mapping.model_dump(), mapping.createdAt, replace=True)
        return mapping

    def list_slack_channel_mappings(self) -> List[SlackChannelMapping]:
        return [SlackChannelMapping(**json.loads(row["payload"])) for row in self._list_rows("slack_channel_mappings")]

    def get_slack_channel_mapping(self, mapping_id: str) -> SlackChannelMapping | None:
        row = self._get_row("slack_channel_mappings", mapping_id)
        return SlackChannelMapping(**json.loads(row["payload"])) if row else None

    def create_slack_channel_mapping(self, mapping_input: SlackChannelMappingCreate) -> SlackChannelMapping:
        now = now_iso()
        normalized_channel_id = mapping_input.slackChannelId.strip()
        normalized_channel_name = mapping_input.slackChannelName.strip()
        if not normalized_channel_id or not normalized_channel_name:
            raise ValueError("Slack channel id and name are required.")
        for existing in self.list_slack_channel_mappings():
            if existing.channelPurpose == mapping_input.channelPurpose and existing.slackChannelId == normalized_channel_id:
                raise ValueError("A Slack channel mapping already exists for this purpose and channel.")
        mapping_input = SlackChannelMappingCreate(
            **{
                **mapping_input.model_dump(),
                "slackChannelId": normalized_channel_id,
                "slackChannelName": normalized_channel_name,
            }
        )
        mapping = SlackChannelMapping(id=new_id(), **mapping_input.model_dump(), createdAt=now, updatedAt=now)
        return self.save_slack_channel_mapping(mapping)

    def update_slack_channel_mapping(
        self,
        mapping_id: str,
        patch: SlackChannelMappingPatch | dict,
    ) -> SlackChannelMapping | None:
        current = self.get_slack_channel_mapping(mapping_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_unset=True)
        if isinstance(patch_data.get("slackChannelId"), str):
            patch_data["slackChannelId"] = patch_data["slackChannelId"].strip()
        if isinstance(patch_data.get("slackChannelName"), str):
            patch_data["slackChannelName"] = patch_data["slackChannelName"].strip()
        data = current.model_dump()
        data.update({key: value for key, value in patch_data.items() if value is not None})
        for existing in self.list_slack_channel_mappings():
            if existing.id == mapping_id:
                continue
            if existing.channelPurpose == data["channelPurpose"] and existing.slackChannelId == data["slackChannelId"]:
                raise ValueError("A Slack channel mapping already exists for this purpose and channel.")
        data["updatedAt"] = now_iso()
        return self.save_slack_channel_mapping(SlackChannelMapping(**data))

    def save_slack_message_record(self, message: SlackMessageRecord) -> SlackMessageRecord:
        self._insert_payload("slack_message_records", message.id, message.model_dump(), message.createdAt, replace=True)
        return message

    def list_slack_message_records(self) -> List[SlackMessageRecord]:
        return [SlackMessageRecord(**json.loads(row["payload"])) for row in self._list_rows("slack_message_records")]

    def save_slack_command_record(self, command: SlackCommandRecord) -> SlackCommandRecord:
        self._insert_payload("slack_command_records", command.id, command.model_dump(), command.createdAt, replace=True)
        return command

    def list_slack_command_records(self) -> List[SlackCommandRecord]:
        return [SlackCommandRecord(**json.loads(row["payload"])) for row in self._list_rows("slack_command_records")]

    def save_kanban_board(self, board: KanbanBoard) -> KanbanBoard:
        self._insert_payload("kanban_boards", board.id, board.model_dump(), board.createdAt, replace=True)
        return board

    def list_kanban_boards(self) -> List[KanbanBoard]:
        return [KanbanBoard(**json.loads(row["payload"])) for row in self._list_rows("kanban_boards")]

    def get_kanban_board(self, board_id: str) -> KanbanBoard | None:
        row = self._get_row("kanban_boards", board_id)
        return KanbanBoard(**json.loads(row["payload"])) if row else None

    def create_kanban_board(self, board_input: KanbanBoardCreate) -> KanbanBoard:
        now = now_iso()
        board = KanbanBoard(id=new_id(), **board_input.model_dump(), createdAt=now, updatedAt=now)
        return self.save_kanban_board(board)

    def save_kanban_card(self, card: KanbanCard) -> KanbanCard:
        self._insert_payload("kanban_cards", card.id, card.model_dump(), card.createdAt, replace=True)
        return card

    def list_kanban_cards(self, board_id: str | None = None) -> List[KanbanCard]:
        cards = [KanbanCard(**json.loads(row["payload"])) for row in self._list_rows("kanban_cards")]
        return [card for card in cards if card.boardId == board_id] if board_id else cards

    def get_kanban_card(self, card_id: str) -> KanbanCard | None:
        row = self._get_row("kanban_cards", card_id)
        return KanbanCard(**json.loads(row["payload"])) if row else None

    def create_kanban_card(self, board_id: str, card_input: KanbanCardCreate) -> KanbanCard:
        now = now_iso()
        for existing in self.list_kanban_cards(board_id):
            if card_input.relatedWorkflowRunId and existing.relatedWorkflowRunId == card_input.relatedWorkflowRunId:
                return self.update_kanban_card(existing.id, card_input.model_dump(exclude_unset=True)) or existing
            if card_input.relatedArtifactId and existing.relatedArtifactId == card_input.relatedArtifactId:
                return self.update_kanban_card(existing.id, card_input.model_dump(exclude_unset=True)) or existing
            if card_input.relatedApprovalGateId and existing.relatedApprovalGateId == card_input.relatedApprovalGateId:
                return self.update_kanban_card(existing.id, card_input.model_dump(exclude_unset=True)) or existing
        card = KanbanCard(id=new_id(), boardId=board_id, **card_input.model_dump(), createdAt=now, updatedAt=now)
        return self.save_kanban_card(card)

    def update_kanban_card(self, card_id: str, patch: KanbanCardPatch | dict) -> KanbanCard | None:
        current = self.get_kanban_card(card_id)
        if current is None:
            return None
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_unset=True)
        data = current.model_dump()
        data.update({key: value for key, value in patch_data.items() if value is not None})
        data["updatedAt"] = now_iso()
        return self.save_kanban_card(KanbanCard(**data))

    def save_model_route_decision(self, decision: ModelRouteDecision) -> ModelRouteDecision:
        self._insert_payload("model_route_decisions", decision.id, decision.model_dump(), decision.createdAt, replace=True)
        return decision

    def list_model_route_decisions(self) -> List[ModelRouteDecision]:
        return [ModelRouteDecision(**json.loads(row["payload"])) for row in self._list_rows("model_route_decisions")]

    def get_execution_settings(self) -> ExecutionSettings | None:
        row = self._get_row("execution_settings", "default")
        return ExecutionSettings(**json.loads(row["payload"])) if row else None

    def save_execution_settings(self, settings: ExecutionSettings) -> ExecutionSettings:
        self._insert_payload("execution_settings", settings.id, settings.model_dump(), settings.updatedAt, replace=True)
        return settings

    def update_execution_settings(self, patch: ExecutionSettingsPatch | dict) -> ExecutionSettings:
        current = self.get_execution_settings()
        if current is None:
            current = ExecutionSettings(updatedAt=now_iso())
        patch_data = patch if isinstance(patch, dict) else patch.model_dump(exclude_none=True)
        data = current.model_dump()
        data.update(patch_data)
        data["updatedAt"] = now_iso()
        return self.save_execution_settings(ExecutionSettings(**data))

    def save_execution_recommendation(
        self,
        recommendation: ExecutionOptimizationRecommendation,
    ) -> ExecutionOptimizationRecommendation:
        self._insert_payload(
            "execution_recommendations",
            recommendation.id,
            recommendation.model_dump(),
            recommendation.createdAt,
            replace=True,
        )
        return recommendation

    def list_execution_recommendations(self) -> List[ExecutionOptimizationRecommendation]:
        return [
            ExecutionOptimizationRecommendation(**json.loads(row["payload"]))
            for row in self._list_rows("execution_recommendations")
        ]

    def save_model_benchmark_result(self, result: OllamaBenchmarkResult) -> OllamaBenchmarkResult:
        self._insert_payload("model_benchmark_results", result.model + ":" + result.createdAt, result.model_dump(), result.createdAt, replace=True)
        return result

    def list_model_benchmark_results(self) -> List[OllamaBenchmarkResult]:
        return [
            OllamaBenchmarkResult(**json.loads(row["payload"]))
            for row in self._list_rows("model_benchmark_results")
        ]

    def save_outreach_draft(self, draft: OutreachDraft) -> OutreachDraft:
        self._insert_payload("outreach_drafts", draft.id, draft.model_dump(), draft.createdAt, replace=True)
        return draft

    def list_outreach_drafts(self) -> List[OutreachDraft]:
        return [OutreachDraft(**json.loads(row["payload"])) for row in self._list_rows("outreach_drafts")]

    def create_agent_feedback(self, payload: AgentFeedbackCreate) -> AgentFeedback:
        feedback = AgentFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("agent_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_agent_feedback(self) -> List[AgentFeedback]:
        return [AgentFeedback(**json.loads(row["payload"])) for row in self._list_rows("agent_feedback")]

    def create_mission_feedback(self, payload: MissionFeedbackCreate) -> MissionFeedback:
        feedback = MissionFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("mission_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_mission_feedback(self) -> List[MissionFeedback]:
        return [MissionFeedback(**json.loads(row["payload"])) for row in self._list_rows("mission_feedback")]

    def create_lead_feedback(self, payload: LeadFeedbackCreate) -> LeadFeedback:
        feedback = LeadFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("lead_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_lead_feedback(self) -> List[LeadFeedback]:
        return [LeadFeedback(**json.loads(row["payload"])) for row in self._list_rows("lead_feedback")]

    def create_recommendation_feedback(self, payload: RecommendationFeedbackCreate) -> RecommendationFeedback:
        feedback = RecommendationFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("recommendation_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_recommendation_feedback(self) -> List[RecommendationFeedback]:
        return [RecommendationFeedback(**json.loads(row["payload"])) for row in self._list_rows("recommendation_feedback")]

    def create_route_feedback(self, payload: RouteFeedbackCreate) -> RouteFeedback:
        feedback = RouteFeedback(**payload.model_dump(), id=new_id(), createdAt=now_iso())
        self._insert_payload("route_feedback", feedback.id, feedback.model_dump(), feedback.createdAt, replace=True)
        return feedback

    def list_route_feedback(self) -> List[RouteFeedback]:
        return [RouteFeedback(**json.loads(row["payload"])) for row in self._list_rows("route_feedback")]

    def save_learning_insight(self, insight: LearningInsight) -> LearningInsight:
        self._insert_payload("learning_insights", insight.id, insight.model_dump(), insight.createdAt, replace=True)
        return insight

    def list_learning_insights(self) -> List[LearningInsight]:
        return [LearningInsight(**json.loads(row["payload"])) for row in self._list_rows("learning_insights")]

    def save_scoring_adjustment(self, adjustment: ScoringAdjustment) -> ScoringAdjustment:
        self._insert_payload("scoring_adjustments", adjustment.id, adjustment.model_dump(), adjustment.createdAt, replace=True)
        return adjustment

    def list_scoring_adjustments(self) -> List[ScoringAdjustment]:
        return [ScoringAdjustment(**json.loads(row["payload"])) for row in self._list_rows("scoring_adjustments")]

    def get_scoring_adjustment(self, adjustment_id: str) -> ScoringAdjustment | None:
        row = self._get_row("scoring_adjustments", adjustment_id)
        return ScoringAdjustment(**json.loads(row["payload"])) if row else None

    def update_scoring_adjustment(self, adjustment_id: str, patch: ScoringAdjustmentPatch) -> ScoringAdjustment | None:
        current = self.get_scoring_adjustment(adjustment_id)
        if current is None:
            return None
        data = current.model_dump()
        data.update(patch.model_dump(exclude_none=True))
        data["updatedAt"] = now_iso()
        return self.save_scoring_adjustment(ScoringAdjustment(**data))

    def save_agent_performance_summary(self, summary: AgentPerformanceSummary) -> AgentPerformanceSummary:
        self._insert_payload("agent_performance_summaries", summary.id, summary.model_dump(), summary.updatedAt, replace=True)
        return summary

    def list_agent_performance_summaries(self) -> List[AgentPerformanceSummary]:
        return [AgentPerformanceSummary(**json.loads(row["payload"])) for row in self._list_rows("agent_performance_summaries")]

    def get_app_setting(self, key: str) -> AppSetting | None:
        row = self._get_row("app_settings", key)
        return AppSetting(**json.loads(row["payload"])) if row else None

    def save_app_setting(self, key: str, value: Any) -> AppSetting:
        setting = AppSetting(id=key, key=key, value=value, updatedAt=now_iso())
        self._insert_payload("app_settings", key, setting.model_dump(), setting.updatedAt, replace=True)
        return setting

    def list_app_settings(self) -> List[AppSetting]:
        return [AppSetting(**json.loads(row["payload"])) for row in self._list_rows("app_settings")]

    def get_database_status(self) -> DatabaseStatusResponse:
        record_counts = self._record_counts()
        warnings = list(self._startup_warnings)
        if self._pending_migrations:
            warnings.append(f"{len(self._pending_migrations)} pending migrations detected.")
        if not self.db_path.exists():
            warnings.append("Database file does not exist on disk.")
        return DatabaseStatusResponse(
            databaseConnected=True,
            databasePath=str(self.db_path),
            schemaVersion=self.schema_version,
            appliedMigrations=self._applied_migrations,
            pendingMigrations=self._pending_migrations,
            tableCount=len(record_counts),
            recordCounts=record_counts,
            databaseSizeBytes=self.db_path.stat().st_size if self.db_path.exists() else 0,
            lastInitializedAt=self._last_initialized_at,
            lastBackup=self.get_last_backup(),
            warnings=warnings,
        )

    def export_system_data(self) -> SystemExportResponse:
        return SystemExportResponse(
            metadata={
                "databasePath": str(self.db_path),
                "databaseConnected": True,
                "warningCount": len(self._startup_warnings),
            },
            exportedAt=now_iso(),
            schemaVersion=self.schema_version,
            agents=self.list_agents(),
            divisions=self.list_divisions(),
            runtimeProfiles=self.list_runtime_profiles(),
            modelProviders=self.list_model_providers(),
            tools=self.list_tool_definitions(),
            toolPermissions=self.list_tool_permissions(),
            toolExecutions=self.list_tool_executions(),
            toolAccessDecisions=self.list_tool_access_decisions(),
            autonomousRunState=self.get_autonomous_run_state(),
            autonomousRunCycles=self.list_autonomous_cycles(),
            autonomousRoutines=self.list_autonomous_routines(),
            openAIProviderSettings=self.get_openai_settings(),
            mailDraftTasks=self.list_mail_draft_tasks(),
            mailProviderStatus=self.get_mail_provider_status(),
            mailMessageSummaries=self.list_mail_message_summaries(),
            mailDrafts=self.list_mail_drafts(),
            mailWorkflowRuns=self.list_mail_workflow_runs(),
            adminTasks=self.list_admin_tasks(),
            ecommerceIdeas=self.list_ecommerce_ideas(),
            ecommerceNiches=self.list_ecommerce_niches(),
            productConcepts=self.list_product_concepts(),
            listingDrafts=self.list_listing_drafts(),
            pricingAnalyses=self.list_pricing_analyses(),
            ipRiskReviews=self.list_ip_risk_reviews(),
            ecommerceWorkflowRuns=self.list_ecommerce_workflow_runs(),
            ecommerceFeedback=self.list_ecommerce_feedback(),
            executionSettings=self.get_execution_settings(),
            executionRecommendations=self.list_execution_recommendations(),
            modelBenchmarkResults=self.list_model_benchmark_results(),
            missions=self.list_missions(),
            missionPlans=self.list_mission_plans(),
            missionSteps=self.list_mission_steps(),
            approvalGates=self.list_approval_gates(),
            orchestratorRuns=self.list_orchestrator_runs(),
            agentTasks=self.list_agent_tasks(),
            agentExecutions=self.list_agent_executions(),
            routeDecisions=self.list_model_route_decisions(),
            leads=self.list_leads(),
            digitalPresenceAudits=self.list_digital_presence_audits(),
            websiteAudits=self.list_website_audits(),
            noWebsiteOpportunities=self.list_no_website_opportunities(),
            marketProfiles=self.list_market_profiles(),
            trendItems=self.list_trends(),
            marketOpportunities=self.list_opportunities(),
            outreachDrafts=self.list_outreach_drafts(),
            leadOutcomes=self.list_lead_outcomes(),
            learningMemory=self.list_learning_memory(),
            learningInsights=self.list_learning_insights(),
            scoringAdjustments=self.list_scoring_adjustments(),
            agentPerformanceSummaries=self.list_agent_performance_summaries(),
            agentFeedback=self.list_agent_feedback(),
            missionFeedback=self.list_mission_feedback(),
            leadFeedback=self.list_lead_feedback(),
            recommendationFeedback=self.list_recommendation_feedback(),
            routeFeedback=self.list_route_feedback(),
            slackProviderStatus=self.get_slack_provider_status(),
            slackChannelMappings=self.list_slack_channel_mappings(),
            slackMessageRecords=self.list_slack_message_records(),
            slackCommandRecords=self.list_slack_command_records(),
            kanbanBoards=self.list_kanban_boards(),
            kanbanCards=self.list_kanban_cards(),
        )

    def create_backup(self) -> BackupResponse:
        backup = create_database_backup(self.db_path)
        self.save_app_setting("system.last_backup", backup.model_dump())
        return backup

    def get_last_backup(self) -> BackupResponse | None:
        setting = self.get_app_setting("system.last_backup")
        return BackupResponse(**setting.value) if setting else None

    def run_integrity_check(self) -> IntegrityCheckResponse:
        mission_steps = self.list_mission_steps()
        mission_plan_ids = {plan.id for plan in self.list_mission_plans()}
        mission_step_ids = {step.id for step in mission_steps}
        approval_gates = self.list_approval_gates()
        orphaned_steps = [step.id for step in mission_steps if step.missionPlanId not in mission_plan_ids]
        orphaned_gates = [
            gate.id for gate in approval_gates
            if (
                gate.missionPlanId not in {"autonomous-run", "mail-admin", "tool-access", "ecommerce"}
                and gate.missionPlanId not in mission_plan_ids
            )
            or (gate.missionStepId and gate.missionStepId not in mission_step_ids)
        ]
        orphaned_routes = []
        valid_agents = {agent.name for agent in self.list_agents()}
        valid_runtime_agent_names = {profile.agentName for profile in self.list_runtime_profiles()}
        for decision in self.list_model_route_decisions():
            if (
                valid_agents
                and decision.agentName not in valid_agents
                and decision.agentName not in valid_runtime_agent_names
            ):
                orphaned_routes.append(decision.id)
        invalid_references = []
        duplicate_seed_records = self._duplicate_seed_records()
        missing_defaults = self._missing_required_defaults()
        warnings = []
        if orphaned_steps:
            warnings.append(f"{len(orphaned_steps)} orphaned mission step(s).")
        if orphaned_gates:
            warnings.append(f"{len(orphaned_gates)} orphaned approval gate(s).")
        if duplicate_seed_records:
            warnings.append(f"{len(duplicate_seed_records)} duplicate seed issue(s).")
        if missing_defaults:
            warnings.append(f"{len(missing_defaults)} required default(s) missing.")
        summary = "healthy"
        if warnings:
            summary = "warnings"
        if orphaned_steps or orphaned_gates or missing_defaults:
            summary = "errors" if missing_defaults else "warnings"
        return IntegrityCheckResponse(
            summaryStatus=summary,
            orphanedMissionSteps=orphaned_steps,
            orphanedApprovalGates=orphaned_gates,
            orphanedRouteDecisions=orphaned_routes,
            invalidReferences=invalid_references,
            duplicateSeedRecords=duplicate_seed_records,
            missingRequiredDefaults=missing_defaults,
            warnings=warnings,
        )

    def reset_local_data(self) -> None:
        protected_keys = {"system.last_initialized_at", "system.last_backup"}
        with self._connect() as connection:
            for table in self._list_tables():
                if table == "schema_migrations":
                    continue
                if table == "app_settings":
                    connection.execute(
                        "DELETE FROM app_settings WHERE id NOT IN (?, ?)",
                        tuple(protected_keys),
                    )
                else:
                    connection.execute(f"DELETE FROM {table}")

    def save_status_snapshot(self, snapshot_id: str, payload: Dict[str, Any]) -> None:
        self._insert_payload("backend_status_snapshots", snapshot_id, payload, now_iso(), replace=True)

    def _list_rows(self, table: str) -> List[sqlite3.Row]:
        with self._connect() as connection:
            return list(connection.execute(f"SELECT payload FROM {table} ORDER BY created_at DESC"))

    def _get_row(self, table: str, item_id: str) -> sqlite3.Row | None:
        with self._connect() as connection:
            return connection.execute(f"SELECT payload FROM {table} WHERE id = ?", (item_id,)).fetchone()

    def _insert_payload(
        self,
        table: str,
        item_id: str,
        payload: Dict[str, Any],
        created_at: str,
        replace: bool = False,
    ) -> None:
        statement = "INSERT OR REPLACE" if replace else "INSERT"
        with self._connect() as connection:
            connection.execute(
                f"{statement} INTO {table} (id, payload, created_at) VALUES (?, ?, ?)",
                (item_id, json.dumps(payload), created_at),
            )

    def _list_tables(self) -> List[str]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        return [str(row["name"]) for row in rows]

    def _record_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        with self._connect() as connection:
            for table in self._list_tables():
                counts[table] = int(connection.execute(f"SELECT COUNT(*) AS count FROM {table}").fetchone()["count"])
        return counts
    def _duplicate_seed_records(self) -> List[str]:
        issues: List[str] = []
        with self._connect() as connection:
            duplicate_checks = {
                "agents": "SELECT id, COUNT(*) AS count FROM agents GROUP BY id HAVING count > 1",
                "divisions": "SELECT id, COUNT(*) AS count FROM divisions GROUP BY id HAVING count > 1",
                "model_providers": "SELECT id, COUNT(*) AS count FROM model_providers GROUP BY id HAVING count > 1",
                "agent_runtime_profiles": "SELECT json_extract(payload, '$.agentName') AS name, COUNT(*) AS count FROM agent_runtime_profiles GROUP BY name HAVING count > 1",
                "tool_definitions": "SELECT id, COUNT(*) AS count FROM tool_definitions GROUP BY id HAVING count > 1",
            }
            for table, query in duplicate_checks.items():
                rows = connection.execute(query).fetchall()
                for row in rows:
                    label = row["id"] if "id" in row.keys() else row["name"]
                    issues.append(f"{table}:{label}")
        return issues

    def _missing_required_defaults(self) -> List[str]:
        missing: List[str] = []
        if not self.list_agents():
            missing.append("agents")
        if not self.list_divisions():
            missing.append("divisions")
        if not self.list_runtime_profiles():
            missing.append("agent_runtime_profiles")
        if not self.list_model_providers():
            missing.append("model_providers")
        if self.get_execution_settings() is None:
            missing.append("execution_settings")
        if not self.list_tool_definitions():
            missing.append("tool_definitions")
        if not self.list_autonomous_routines():
            missing.append("autonomous_routines")
        if self.get_mail_provider_status() is None:
            missing.append("mail_provider_status")
        return missing


def _workspace_id(agent_name: str) -> str:
    return agent_name.lower().replace("—", "-").replace("/", "-").replace(" ", "-")
