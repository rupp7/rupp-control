from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .models import (
    BusinessLead,
    BusinessLeadCreate,
    BusinessLeadPatch,
    DigitalPresenceAudit,
    AgentRuntimeProfile,
    AgentRuntimeProfileCreate,
    AgentRuntimeProfilePatch,
    AgentFeedback,
    AgentFeedbackCreate,
    AgentExecutionResult,
    AgentPerformanceSummary,
    Division,
    LeadOutcome,
    LeadFeedback,
    LeadFeedbackCreate,
    LearningInsight,
    LeadResearchTask,
    LearningMemory,
    LocalMarketProfile,
    MarketOpportunity,
    Mission,
    MissionCreate,
    MissionFeedback,
    MissionFeedbackCreate,
    MissionPlan,
    MissionStep,
    NoWebsiteOpportunity,
    AgentTask,
    ApprovalGate,
    ExecutionOptimizationRecommendation,
    ExecutionSettings,
    ExecutionSettingsPatch,
    OrchestratorRun,
    ModelProvider,
    ModelProviderPatch,
    ModelRouteDecision,
    RecommendationFeedback,
    RecommendationFeedbackCreate,
    ResearchRun,
    RouteFeedback,
    RouteFeedbackCreate,
    ScoringAdjustment,
    ScoringAdjustmentPatch,
    TrendItem,
    WebsiteAudit,
    WorkflowRun,
)
from .utils import now_iso, new_id


class SQLiteStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS missions (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            for table in [
                "website_audits",
                "digital_presence_audits",
                "no_website_opportunities",
                "market_profiles",
                "learning_memory",
                "agent_performance_records",
                "lead_outcomes",
                "mission_plans",
                "mission_steps",
                "approval_gates",
                "agent_tasks",
                "agent_executions",
                "orchestrator_runs",
                "agent_runtime_profiles",
                "model_providers",
                "model_route_decisions",
                "divisions",
                "agent_feedback",
                "mission_feedback",
                "lead_feedback",
                "recommendation_feedback",
                "route_feedback",
                "learning_insights",
                "scoring_adjustments",
                "agent_performance_summaries",
                "execution_settings",
                "execution_recommendations",
            ]:
                connection.execute(
                    f"""
                    CREATE TABLE IF NOT EXISTS {table} (
                        id TEXT PRIMARY KEY,
                        payload TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS leads (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS trend_items (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS opportunities (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS research_runs (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS lead_research_tasks (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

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
        return updated

    def save_leads(self, leads: List[BusinessLead]) -> None:
        for lead in leads:
            self._insert_payload("leads", lead.id, lead.model_dump(), lead.createdAt, replace=True)

    def save_workflow_run(self, workflow_run: WorkflowRun) -> WorkflowRun:
        self._insert_payload("workflow_runs", workflow_run.id, workflow_run.model_dump(), workflow_run.createdAt)
        for log in workflow_run.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return workflow_run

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

    def save_lead_research_task(self, task: LeadResearchTask) -> LeadResearchTask:
        self._insert_payload("lead_research_tasks", task.id, task.model_dump(), task.createdAt)
        for log in task.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return task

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
