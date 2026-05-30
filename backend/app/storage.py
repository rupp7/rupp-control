from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .models import BusinessLead, BusinessLeadCreate, Mission, MissionCreate, WorkflowRun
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

    def create_lead(self, lead_input: BusinessLeadCreate) -> BusinessLead:
        now = now_iso()
        lead = BusinessLead(**lead_input.model_dump(), id=new_id(), createdAt=now, updatedAt=now)
        self._insert_payload("leads", lead.id, lead.model_dump(), now)
        return lead

    def save_leads(self, leads: List[BusinessLead]) -> None:
        for lead in leads:
            self._insert_payload("leads", lead.id, lead.model_dump(), lead.createdAt, replace=True)

    def save_workflow_run(self, workflow_run: WorkflowRun) -> WorkflowRun:
        self._insert_payload("workflow_runs", workflow_run.id, workflow_run.model_dump(), workflow_run.createdAt)
        for log in workflow_run.logs:
            self._insert_payload("activity_logs", log.id, log.model_dump(), log.timestamp)
        return workflow_run

    def _list_rows(self, table: str) -> List[sqlite3.Row]:
        with self._connect() as connection:
            return list(connection.execute(f"SELECT payload FROM {table} ORDER BY created_at DESC"))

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
