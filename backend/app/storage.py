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
    LeadOutcome,
    LeadResearchTask,
    LearningMemory,
    LocalMarketProfile,
    MarketOpportunity,
    Mission,
    MissionCreate,
    NoWebsiteOpportunity,
    ResearchRun,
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
