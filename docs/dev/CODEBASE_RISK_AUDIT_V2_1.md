# Codebase Risk Audit v2.1

Current milestone: v2.1 - Production Readiness + Slack Live QA + Agent Operating Loop Hardening.

## GitNexus Findings Used

The user reported GitNexus MCP HTTP endpoints mounted at `/api/mcp` on `localhost:4747`. A local request from the Codex sandbox failed with a connection error, so no live GitNexus graph was available in this pass.

This audit therefore uses direct local code inspection. Treat it as a practical risk audit, not a full dependency graph.

## Highest-Risk Frontend Files

- `src/App.tsx`: largest UI coordinator; many panels, data refresh functions, and section routing live in one file.
- `src/styles/globals.css`: large shared stylesheet with multiple historical visual systems. Risk is accidental cross-page style regression.
- `src/components/tools/SlackKanbanPanel.tsx`: now controls Slack setup, channel mapping, Kanban cards, and sync tests in one component.
- `src/components/command-floor/*`: multiple Command Floor variants are preserved; routing/toggle changes can affect default landing behavior.

## Highest-Risk Backend Files

- `backend/app/main.py`: broad FastAPI route file; Slack, Kanban, workflows, providers, and system endpoints are coupled here.
- `backend/app/storage.py`: JSON-payload persistence for many models; schema-compatible defaults are important.
- `backend/app/migrations.py`: migration integrity is critical because the app relies on seeded records and payload tables.
- `backend/app/slack_provider.py`: external provider boundary; must not leak tokens or crash workflows on Slack failure.
- `backend/app/orchestrator.py`, `backend/app/autonomous.py`, `backend/app/agent_workspaces.py`: workflow execution and observability are coupled through mission/run/event state.

## Large/Coupled Areas

- App shell and panels are still centralized in `App.tsx`.
- Backend routes remain centralized in `main.py`.
- Persistence is flexible but payload-based, so model defaults are the migration compatibility layer for many changes.
- Slack/Kanban depends on storage, tool access, approvals, agent workspace events, and frontend setup UI.

## Duplicate/Stale Risk

- Command Floor has Classic, V2, Prototype, and 3D variants. They are intentionally preserved for fallback but should not all grow feature logic.
- Several status panels fetch overlapping provider/readiness data. v2.1 adds `/operations/live-summary` and `/system/production-readiness` to reduce future duplication.
- Historical visual classes remain in `globals.css`; cleanup should be incremental.

## Refactor Boundaries Recommended

- Split backend Slack/Kanban route handlers out of `main.py` once behavior is stable.
- Move App-level data orchestration into feature hooks by area.
- Extract Slack setup checklist and Kanban board into separate frontend components.
- Keep provider modules side-effect-light: status endpoints must not start live listeners or post messages.

## Intentionally Not Refactored

- No broad App.tsx rewrite.
- No storage backend migration.
- No Slack Socket Mode live listener implementation.
- No Command Floor cleanup beyond preserving existing behavior.
- No production database migration to Supabase.
