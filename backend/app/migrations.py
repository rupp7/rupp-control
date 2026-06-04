from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    apply: Callable


PAYLOAD_TABLES = [
    "agents",
    "missions",
    "leads",
    "workflow_runs",
    "activity_logs",
    "trend_items",
    "opportunities",
    "research_runs",
    "lead_research_tasks",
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
    "model_benchmark_results",
    "outreach_drafts",
    "app_settings",
    "backend_status_snapshots",
    "tool_definitions",
    "tool_permissions",
    "tool_executions",
    "tool_access_decisions",
    "autonomous_run_state",
    "autonomous_run_cycles",
    "autonomous_routines",
    "openai_provider_settings",
    "mail_draft_tasks",
    "mail_provider_status",
    "mail_message_summaries",
    "mail_drafts",
    "mail_workflow_runs",
    "admin_tasks",
    "ecommerce_product_ideas",
    "ecommerce_niches",
    "product_concepts",
    "listing_drafts",
    "pricing_analyses",
    "ip_risk_reviews",
    "ecommerce_workflow_runs",
    "ecommerce_feedback",
    "model_role_configs",
    "cost_governance_settings",
    "usage_ledger",
    "cost_decisions",
    "model_pricing_configs",
    "real_data_settings",
    "live_operations_settings",
    "agent_workspaces",
    "agent_workspace_events",
    "agent_artifacts",
    "workflow_templates",
    "end_to_end_workflow_runs",
    "slack_provider_status",
    "slack_channel_mappings",
    "slack_message_records",
    "slack_command_records",
    "kanban_boards",
    "kanban_cards",
]


def _create_payload_tables(connection) -> None:
    for table in PAYLOAD_TABLES:
        connection.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {table} (
                id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def _create_indexes(connection) -> None:
    for table in PAYLOAD_TABLES:
        connection.execute(
            f"CREATE INDEX IF NOT EXISTS idx_{table}_created_at ON {table} (created_at DESC)"
        )


def _create_tool_access_tables(connection) -> None:
    for table in [
        "tool_definitions",
        "tool_permissions",
        "tool_executions",
        "tool_access_decisions",
        "autonomous_run_state",
        "autonomous_run_cycles",
        "autonomous_routines",
        "openai_provider_settings",
        "mail_draft_tasks",
        "mail_provider_status",
        "mail_message_summaries",
        "mail_drafts",
        "mail_workflow_runs",
        "admin_tasks",
        "ecommerce_product_ideas",
        "ecommerce_niches",
        "product_concepts",
        "listing_drafts",
        "pricing_analyses",
        "ip_risk_reviews",
        "ecommerce_workflow_runs",
        "ecommerce_feedback",
        "model_role_configs",
        "cost_governance_settings",
        "usage_ledger",
        "cost_decisions",
        "model_pricing_configs",
        "real_data_settings",
        "live_operations_settings",
        "agent_workspaces",
        "agent_workspace_events",
        "agent_artifacts",
            "workflow_templates",
            "end_to_end_workflow_runs",
            "slack_provider_status",
            "slack_channel_mappings",
            "slack_message_records",
            "slack_command_records",
            "kanban_boards",
            "kanban_cards",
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
            f"CREATE INDEX IF NOT EXISTS idx_{table}_created_at ON {table} (created_at DESC)"
        )


MIGRATIONS = [
    Migration(version=1, name="create_payload_tables", apply=_create_payload_tables),
    Migration(version=2, name="create_payload_indexes", apply=_create_indexes),
    Migration(version=3, name="create_tool_access_tables", apply=_create_tool_access_tables),
    Migration(version=4, name="create_autonomous_run_tables", apply=_create_tool_access_tables),
    Migration(version=5, name="create_mail_admin_tables", apply=_create_tool_access_tables),
    Migration(version=6, name="create_ecommerce_tables", apply=_create_tool_access_tables),
    Migration(version=7, name="create_model_cost_real_data_tables", apply=_create_tool_access_tables),
    Migration(version=8, name="create_live_operations_tables", apply=_create_tool_access_tables),
    Migration(version=9, name="create_agent_workspace_workflow_tables", apply=_create_tool_access_tables),
    Migration(version=10, name="gmail_oauth_mail_metadata", apply=_create_tool_access_tables),
    Migration(version=11, name="slack_command_center_kanban_tables", apply=_create_tool_access_tables),
]
