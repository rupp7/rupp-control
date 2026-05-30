# Architecture

Mission Control is a local-first desktop cockpit for supervised agent workflows.

## System Components

### Tauri Desktop App

Tauri provides the macOS desktop shell. It hosts the React frontend and will later provide secure bridges to local backend processes and OS-level capabilities.

### React UI

The React app is the command cockpit. It owns the visible mission queue, Alfonzo console, agent registry, approvals, activity logs, memory notes, business opportunities, system status, guardrails, and integration readiness.

### Local State and Persistence

Current runtime state lives in React. Missions, activity logs, memory notes, Alfonzo assessments, and business leads persist to browser `localStorage` for now. This is intentionally simple until a local database or backend persistence layer is added.

### Service Stubs

`src/services/*` contains local placeholder adapters for future integrations. Each service exposes health/status without calling real APIs. Future work should add typed command methods behind these adapters.

### Future Local Backend Agent Server

The local backend agent server lives in `backend/` and is implemented with FastAPI. It currently exposes local endpoints for health, agent registry, Boss Agent assessment, backend-side missions, business leads, and a placeholder Local Business Opportunity Scanner workflow.

The backend uses SQLite for local persistence at `backend/mission_control_backend.sqlite3`. It does not call paid APIs, scrape websites, send emails, execute trades, post listings, or publish content.

The backend should become the execution broker. It should own credentials, queue workers, model/tool calls, file boundaries, audit logs, email queues, lead discovery integrations, and approval enforcement. React should not call external APIs directly.

### Alfonzo

Alfonzo is the operational head of the system. Alfonzo assesses user goals, challenges weak requests, creates missions, delegates work, reviews results, evaluates risk, and determines approval requirements.

### Sub-Agents

Planned agents:

- Alfonzo
- News / Intel Agent
- Research Agent
- Builder Agent
- Critic / Risk Agent
- E-Commerce Agent
- Automation Agent
- Finance Watcher Agent
- Memory Agent
- Local Business Scout
- Web Audit Agent
- Social Media Audit Agent
- Offer Strategy Agent
- Outreach Agent
- Mail Agent
- Market Trends Agent

### Workflows and Tools

Workflows should be mission-driven. Tools may include Codex CLI, Ollama, OpenClaw, n8n, RSS/news APIs, Shopify, Etsy, Printify, finance data providers, local files, browser/computer control, email providers, maps/directories, website audits, and social media audits. Every real tool must route through a service adapter or the local backend.

No real email, scraping, Google, Yelp, Shopify, Etsy, paid API, or finance execution integration should be called until explicitly implemented.

### Frontend / Backend Contract

- Frontend backend client: `src/services/backendClient.ts`.
- Backend base URL: `http://127.0.0.1:8765`.
- Frontend must show disconnected status if backend is offline.
- Frontend local state remains the fallback source of truth until backend sync is deliberately implemented.

### Approval Gates

Approval gates protect irreversible, costly, public, regulated, reputation-impacting, or potentially destructive actions. The UI must keep these gates visible and enforce them before execution.

## Mission Flow

1. User command: the user gives Alfonzo a high-level goal.
2. Alfonzo assessment: Alfonzo evaluates objective, risk, approval requirements, likely agent, blockers, and next action.
3. Mission creation: Alfonzo or the user creates missions in local state.
4. Assignment: missions are assigned to sub-agents.
5. Approval check: the system checks whether approval is required before execution.
6. Execution: current implementation is local-only; future execution routes through the local backend.
7. Logging: every mission action creates a timestamped activity log entry.
8. Completion/review: completed, failed, rejected, or blocked missions remain visible for review.

## Local Business Opportunity Scanner Flow

User goal: "Find local businesses that could use social media marketing or web services."

Alfonzo should:

1. Break the goal into missions.
2. Assign lead discovery to Local Business Scout.
3. Assign website review to Web Audit Agent.
4. Assign social review to Social Media Audit Agent.
5. Assign offer creation to Offer Strategy Agent.
6. Assign outreach drafting to Outreach Agent.
7. Require approval before Mail Agent sends anything.

The current UI stores local `BusinessLead` records and `OutreachDraft` placeholders. This is not connected to email, scraping, Google, Yelp, or paid APIs.

The backend placeholder workflow also creates SQLite-backed sample leads and activity logs when `POST /workflows/local-business-scan` is triggered.

## Autostart

Future open-at-login support should use the official Tauri autostart plugin. Autostart must be optional, user-controlled from a settings surface, and disabled by default.

## Design Constraints

- Keep the UI truthful about connection state.
- Preserve local workflows before adding external execution.
- Prefer narrow typed modules over broad implicit behavior.
- Never bypass guardrails for speed.
