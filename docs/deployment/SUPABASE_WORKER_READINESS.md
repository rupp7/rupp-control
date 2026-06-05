# Supabase and Worker Readiness

Mission Control remains local-first in v2.1. This document defines the future path without migrating data yet.

## Why Supabase Later

Supabase may be useful for cloud Postgres, auth, realtime logs, queues/job metadata, and remote dashboard state. It is not required for the current local Tauri app.

## What Stays Local For Now

- Tauri UI and local backend.
- Local secrets and OAuth tokens.
- SQLite development database.
- Local OpenAI/Gmail/Slack environment configuration.

## Migration Candidates

- Agent workspaces and workspace events.
- Workflow runs and workflow templates.
- Artifact metadata, not sensitive raw content by default.
- Kanban boards and cards.
- Approval gates.
- Slack message records and command records.
- Learning insights and feedback summaries.

## Do Not Move Blindly

- Raw secrets.
- OAuth access or refresh tokens.
- Raw email bodies.
- Local runtime files.
- Provider credentials.

## Future Worker Process

A worker process can eventually handle background routines, scheduled scans, Slack sync jobs, Gmail polling/drafting, OpenAI task execution, and recurring workflow runs.

Worker prerequisites:

- Stable job schema.
- Idempotent workflow step execution.
- Approval-gate pause/resume semantics.
- Provider retry/backoff rules.
- Secrets strategy outside SQLite.

## Blockers Before Supabase

- Define stable schema boundaries.
- Add a worker abstraction.
- Decide deployment target.
- Define secret storage.
- Keep local development path intact.
