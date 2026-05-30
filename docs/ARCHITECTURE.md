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

The local backend agent server lives in `backend/` and is implemented with FastAPI. It currently exposes local endpoints for health, agent registry, Boss Agent assessment, backend-side missions, business leads, trend research, market opportunities, and guarded local business workflows.

The backend uses SQLite for local persistence at `backend/mission_control_backend.sqlite3`. It does not call paid APIs, send emails, execute trades, post listings, or publish content. The Market Trends Agent may attempt conservative public RSS reads through a source abstraction and falls back to deterministic local items when unavailable.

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
- Florida Local Business Scout
- Digital Presence Detective
- No-Website Opportunity Agent
- Outreach Draft Agent
- Learning Memory Engine

### Workflows and Tools

Workflows should be mission-driven. Tools may include Codex CLI, Ollama, OpenClaw, n8n, RSS/news APIs, Shopify, Etsy, Printify, finance data providers, local files, browser/computer control, email providers, maps/directories, website audits, and social media audits. Every real tool must route through a service adapter or the local backend.

No real email, scraping, Google, Yelp, Shopify, Etsy, paid API, or finance execution integration should be called until explicitly implemented.

### Research Source Abstraction

Backend research services use `ResearchSource` records and source clients. The first working implementation is a basic RSS fetcher with a timeout and limited item count. This keeps sources swappable for future manual, RSS, search, or paid providers without changing agent logic.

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

Updated workflow behavior:

1. Boss Agent receives the high-level goal.
2. Market Trends Agent identifies opportunity categories.
3. Boss Agent creates suggested missions only for worthwhile opportunities.
4. Local Business Scout creates lead research tasks.
5. Web Audit Agent and Social Media Audit Agent remain queued/planned unless real analysis is implemented.
6. Outreach Agent may draft placeholders only.
7. Mail Agent remains disabled for sending.

## Florida Business Intelligence Engine

The Florida Business Intelligence Engine expands the lead workflow into a research, scoring, audit, offer, draft, and learning system for Jacksonville, Tallahassee, Orlando, and Tampa.

Backend responsibilities:

- Store richer `BusinessLead` records with city, state, source type, website status, social status, Google Business status, opportunity score, confidence score, difficulty score, estimated value, risk level, digital presence summary, weaknesses, suggested offer, and approval status.
- Run Digital Presence Detective checks from available lead data.
- Run Website Audit Agent on the homepage only, with timeout and no crawling.
- Run No-Website Opportunity Agent when a lead has missing or unknown website presence.
- Run Offer Strategy Agent to convert evidence into service packages.
- Run Outreach Draft Agent for draft-only email/DM copy that cannot be sent.
- Run Learning Memory Engine to store outcome patterns, strongest cities/categories, common weaknesses, and Boss Agent reflections.
- Rank leads with the Opportunity Scoring Engine before Alfonzo recommends action.

Important backend endpoints include:

- `GET /leads`, `POST /leads`, `GET /leads/{leadId}`, `PATCH /leads/{leadId}`.
- `POST /leads/{leadId}/digital-presence-audit`.
- `POST /leads/{leadId}/audit-website`.
- `POST /leads/{leadId}/no-website-opportunity`.
- `POST /leads/{leadId}/generate-offer`.
- `POST /leads/{leadId}/draft-outreach`.
- `POST /leads/{leadId}/record-outcome`.
- `GET /website-audits`, `POST /website-audits`, `GET /website-audits/{auditId}`.
- `GET /digital-presence-audits`, `POST /digital-presence-audits`.
- `GET /market-profiles`, `POST /market-profiles/generate`.
- `GET /learning-memory`, `POST /learning-memory`, `POST /learning-memory/summarize-lessons`.
- `POST /workflows/florida-business-intelligence-scan`.

The frontend Florida Business Intelligence area is a cockpit for these local backend actions. It must clearly label placeholder/manual/imported/live-researched data and keep outreach approval-gated.

## Autostart

Future open-at-login support should use the official Tauri autostart plugin. Autostart must be optional, user-controlled from a settings surface, and disabled by default.

## Design Constraints

- Keep the UI truthful about connection state.
- Preserve local workflows before adding external execution.
- Prefer narrow typed modules over broad implicit behavior.
- Never bypass guardrails for speed.
