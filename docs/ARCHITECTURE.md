# Architecture

Mission Control is a local-first desktop cockpit for supervised agent workflows.

## Operating Model

Alfonzo Command Center is the main entry point. The user should primarily state outcomes to Alfonzo. Alfonzo classifies intent, selects a division, chooses a workflow, checks tool access, creates a mission plan when useful, delegates to sub-agents, runs safe local steps, and stops at approval gates.

The top-level UI is organized as:

- Command Center: primary Alfonzo intake, routing, recommendations, pending approvals, and timeline.
- Operations: mission plans, steps, approval gates, run history, manual missions, and logs.
- Divisions: specialized business areas and their workflows.
- Tools & Access: tool registry, model/provider status, execution controls, model router, and agent runtime profiles.
- Learning: feedback, learning insights, scoring adjustments, route feedback, and memory.
- System: database, backups, integrity, guardrails, docs, integrations, and settings.

## System Components

### Tauri Desktop App

Tauri provides the macOS desktop shell. It hosts the React frontend and will later provide secure bridges to local backend processes and OS-level capabilities.

### React UI

The React app is the command cockpit. It owns the visible mission queue, Alfonzo console, agent registry, approvals, activity logs, memory notes, business opportunities, system status, guardrails, and integration readiness.

### Local State and Persistence

Current runtime state lives in React. Frontend missions, activity logs, memory notes, Alfonzo assessments, and business leads persist to browser `localStorage`.

Backend operational memory is now persisted to SQLite at `backend/data/mission_control.db` by default, with `MISSION_CONTROL_DB_PATH` available as an override. The backend applies versioned schema migrations on startup through `backend/app/migrations.py` and records them in `schema_migrations`.

The persistence split is intentional:

- React keeps local-first UI continuity.
- FastAPI keeps durable operational state for missions, plans, leads, executions, route decisions, feedback, learning, and runtime controls.

### Service Stubs

`src/services/*` contains local placeholder adapters for future integrations. Each service exposes health/status without calling real APIs. Future work should add typed command methods behind these adapters.

### Future Local Backend Agent Server

The local backend agent server lives in `backend/` and is implemented with FastAPI. It currently exposes local endpoints for health, agent registry, Boss Agent assessment, backend-side missions, business leads, trend research, market opportunities, guarded local business workflows, and autonomous mission orchestration.

The backend uses SQLite for local persistence at `backend/data/mission_control.db` by default. It does not call paid APIs, send emails, execute trades, post listings, or publish content. The Market Trends Agent may attempt conservative public RSS reads through a source abstraction and falls back to deterministic local items when unavailable.

Startup responsibilities:

- create the data directory if it does not exist
- initialize the database
- apply pending migrations
- seed required defaults without duplication
- report schema version and startup warnings

The backend should become the execution broker. It should own credentials, queue workers, model/tool calls, file boundaries, audit logs, email queues, lead discovery integrations, and approval enforcement. React should not call external APIs directly.

### Database and Migration Layer

The SQLite layer is intentionally simple and versioned.

- `backend/app/database.py` handles path resolution, initialization, migration execution, and backup creation.
- `backend/app/migrations.py` defines ordered migrations and tracks them in `schema_migrations`.
- `backend/app/storage.py` preserves the route-facing storage API and uses SQLite under the hood.

Persisted categories include:

- core registry/runtime data
- mission/workflow data
- execution records
- Florida Business Intelligence records
- learning and feedback records
- app settings and benchmark results

The backend also exposes operational persistence tooling:

- database status
- JSON export
- timestamped backups
- guarded reset with explicit confirmation
- integrity checks for orphaned references, duplicate seeds, and missing defaults

### Alfonzo - Boss Agent

Boss Agent is the role. Alfonzo is the persona running the role. Alfonzo assesses user goals, challenges weak requests, creates missions, delegates work, reviews results, evaluates risk, and determines approval requirements.

`GET /alfonzo/status` is the source of truth for Alfonzo runtime state. It reports the current execution mode, selected provider/model, provider health, whether real-model execution is enabled, whether fallback is active, why fallback is active, cloud/local allowance, last execution metadata, and recommended action. Command Center, Run Mode, Execution Control, Runtime, and mission-step views should align with this status rather than inferring Alfonzo state from stale local UI state.

### Autonomous Mission Orchestrator

The Autonomous Mission Orchestrator is a backend system for turning high-level goals into ordered mission plans. It stores `MissionPlan`, `MissionStep`, `OrchestratorRun`, `ApprovalGate`, and `AgentTask` records in SQLite.

Responsibilities:

- Ask Alfonzo to create useful steps, not busywork.
- Assign each step to the correct sub-agent.
- Track dependencies between steps.
- Automatically run safe planning, research, scoring, drafting, ranking, learning, and logging steps.
- Pause at approval gates before external, paid, destructive, publishing, financial, legal, or reputation-impacting actions.
- Store run history and final Boss Agent summaries.

Endpoints:

- `POST /orchestrator/plan`.
- `POST /orchestrator/run/{missionPlanId}`.
- `GET /orchestrator/runs`.
- `GET /mission-plans`.
- `GET /mission-plans/{missionPlanId}`.
- `GET /approval-gates`.
- `POST /approval-gates/{approvalGateId}/approve`.
- `POST /approval-gates/{approvalGateId}/reject`.

### Agent Runtime Layer and Model Router

Mission Control supports multiple divisions. Florida local business intelligence is one division, not the whole system.

Default divisions:

- Local Business.
- E-Commerce.
- Content Creation.
- Market Intelligence.
- Builder / Coding.
- Finance Watcher.
- Automation.
- Memory / Learning.
- Command.

The Agent Runtime Layer stores `Division`, `AgentRuntimeProfile`, `ModelProvider`, and `ModelRouteDecision` records. Runtime profiles define which model/provider an agent should use, fallback behavior, task types, autonomy level, max risk without approval, tool permissions, memory access, and cost sensitivity.

The Model Router accepts agent name, task type, risk level, cost sensitivity, and required capabilities. It returns a selected provider/model and records why. In this phase it only routes to stubs and deterministic fallback. It does not make real paid model calls.

The router may consider route feedback and agent performance summaries when selecting future routes. Negative feedback can lower the priority of a provider/model for a specific agent and task type, but the router still cannot silently escalate to paid/cloud providers unless they are configured and allowed.

v1.5 adds role-based model mapping and cost governance:

- `ModelRoleConfig` maps task roles such as `alfonzo_executive`, `critic_risk`, `research`, `drafting`, `ecommerce_ideation`, and `mail_drafting` to primary, secondary, and fallback providers.
- OpenAI may be primary for Alfonzo and high-value reasoning only when configured, enabled, mode-permitted, and budget-allowed.
- Ollama/local secondary routing remains available.
- Deterministic fallback remains available for offline, smoke-test, provider-failure, and emergency continuity.
- `CostGovernanceSettings`, `UsageLedgerEntry`, `CostDecision`, and `ModelPricingConfig` provide app-level spend control before cloud calls.

### Real Agent Execution Layer

v0.7 adds a real execution layer behind the runtime router.

- `backend/app/ollama_client.py` performs Ollama health checks, model discovery, and local generation calls against `http://localhost:11434`.
- `backend/app/agent_executor.py` accepts agent name, division, task type, prompt, risk, capabilities, and optional mission context.
- The executor always records an `AgentExecutionResult`.
- Execution results are explicitly labeled:
  - `real_model`
  - `deterministic_fallback`
  - `placeholder`
  - `failed`

This distinction matters. Route selection alone is not proof that a model ran. The UI should show the actual execution mode, selected provider/model, fallback flag, route reason, output preview, and any execution error.

Default behavior in this phase:

- Alfonzo and Critic / Risk Agent prefer Ollama when it is healthy.
- High-volume local-business operational steps default to deterministic local execution so workflows remain usable on modest hardware.
- If Ollama is unavailable or too slow, execution falls back cleanly and records why.
- No paid/cloud model calls are made.

Runtime endpoints:

- `GET /divisions`.
- `GET /agent-runtime-profiles`.
- `POST /agent-runtime-profiles`.
- `PATCH /agent-runtime-profiles/{profileId}`.
- `GET /model-providers`.
- `PATCH /model-providers/{providerId}`.
- `POST /model-router/route`.
- `GET /model-router/decisions`.

### Tool Access Framework

The Tool Access Framework answers what an agent can actually do right now. It is separate from model routing: choosing a model does not grant access to email, commerce, browser automation, trades, or destructive actions.

Core records:

- `ToolDefinition`: tool status, risk, autonomy level, allowed agents/divisions, approval rules, and whether the tool is read-only, draft-only, write-enabled, destructive, external-facing, paid, credential-required, and configured.
- `ToolPermission`: per-agent/division permissions for read, draft, write, execute, approval, and max risk without approval.
- `ToolAccessDecision`: the explicit allowed/blocked/approval-required decision and reason.
- `ToolExecutionRecord`: the attempted local tool action, status, previews, risk, approval gate, error, and timing.

Default safe tools include deterministic local reasoning, SQLite operational storage, public RSS/news fetch, homepage-only website fetch, and Ollama local model execution when available. Draft or future tools for email, Etsy, Shopify, Printify, social media, trading, browser automation, and Codex remain not configured, disabled, or approval-required until deliberately enabled.

Tool endpoints:

- `GET /tools`.
- `GET /tools/{toolId}`.
- `PATCH /tools/{toolId}`.
- `GET /tools/permissions`.
- `PATCH /tools/permissions/{permissionId}`.
- `POST /tools/check-access`.
- `POST /tools/execute`.
- `GET /tools/executions`.
- `GET /tools/access-decisions`.

Before orchestrator safe steps run, required tools are checked and recorded. Missing, disabled, or approval-required tools block or pause the step. The system must never pretend an unavailable tool ran.

Autonomous Run Mode also checks required tools before safe routines run. A routine that needs an approval-required or unavailable tool should be skipped, blocked, or converted into an approval gate with a clear finding instead of silently failing.

### QA and Runtime Synchronization

v1.4A focuses on reliability rather than feature expansion. Runtime synchronization rules:

- `fallback_only` forces deterministic fallback across Model Router, Agent Executor, Command Center, and Run Mode.
- `local_only` blocks OpenAI/cloud routing.
- Balanced and high-intelligence modes may use configured providers only when health, model availability, role toggles, and permission settings allow them.
- Route decisions must record actual selected provider/model, fallback use, execution mode, setting influence, and route reason.
- Run cycles and mission steps must not remain permanently `running`.
- Backend errors should return a consistent JSON shape with a message and recommended action.

The development smoke test lives at `backend/scripts/smoke_test.py`, with curl examples in `docs/dev/SMOKE_TEST.md`.

### Real Data Mode

`RealDataSettings` controls whether workflows may use placeholder/sample records. Default mode is `real_preferred`: use real configured sources when available, allow placeholder/sample only when clearly labeled. `no_placeholder` blocks placeholder and sample workflow modes until real providers are configured.

Learning and scoring should weight user feedback and real outcomes above placeholder/sample data. Records from placeholder workflows must remain visibly labeled as placeholder, sample, manual, imported, or model-generated.

## Live Operations Setup

v1.6 adds a Live Operations layer over the existing Command Center, Runtime, Tool Access, and approval systems.

`LiveOperationsSettings` supports `development`, `guided_live`, `live_safe`, `live_pilot`, and `paused` modes. `live_pilot` is the recommended first real OpenAI mode: Alfonzo can use an efficient OpenAI model for executive work, Critic/Risk can use OpenAI only when useful, and sub-agents stay local/deterministic unless explicitly allowlisted. It caps cloud calls, requires cost preview, compresses prompts, and keeps outputs short.

The Live Operations status endpoint reports whether Alfonzo is actually on `openai_live`, `ollama_local`, `deterministic_emergency_fallback`, or blocked by missing provider, cost governance, or real-data rules. The UI must not quietly treat fallback as normal in guided/live-safe operation.

Live Pilot defaults are intentionally strict: daily budget `$1.00`, monthly budget `$20.00`, per-run budget `$0.05`, per-cycle budget `$0.15`, max 3 cloud calls per run, max 5 cloud calls per cycle, and no broad sub-agent OpenAI fanout. GPU pods are a future optional infrastructure choice after usage patterns justify sustained local/open-source inference.

## Agent Workspaces And Workflow Templates

v1.7 adds durable agent workspaces and reusable workflow templates.

`AgentWorkspace` records show each agent's current status, current task, mission/run references, completed/failed task counts, approvals requested, XP/level, reliability, usefulness, and notes. `AgentWorkspaceEvent` records are the logs-first evidence trail: assigned, started, tool used, model called, drafted, tested, reviewed, blocked, approval requested, completed, failed, and learned.

`AgentArtifact` records are local outputs produced by agents. Artifacts move through `draft -> reviewed -> approved/rejected -> archived`. Artifact approval only approves internal package use; it does not approve external sending, publishing, spending, deploying, or contacting.

`WorkflowTemplate` defines a reusable end-to-end pipeline with agents, tools, steps, output artifact types, approval rules, and success criteria. `EndToEndWorkflowRun` records started runs, step results, artifacts, approvals, summary, and learning summary.

The first template is `Local Business Service Pipeline`. It finds or organizes a local lead, prepares service assets locally, runs QA/test and risk review, drafts outreach, creates an approval gate before contact, and stores learning notes. No external action is executed by this workflow.

The Real Source Readiness dashboard reports each division's connected tools, missing tools, real record count, placeholder/sample count, next connector, and approval rules. The Approval Console centralizes approval gates and shows requested action, requesting agent, division, risk, payload preview, expected result, and rollback notes.

## Spatial Command Floor UI

v1.9 adds the Command Floor as the default frontend landing view. It is a visual cockpit over existing backend records, not a separate autonomy engine.

The Command Floor reads Alfonzo status, agent workspaces, workspace events, agent artifacts, workflow runs, approval gates, tool definitions, tool executions, tool access decisions, model route decisions, live/source readiness, cost, and system status. It renders rooms for Alfonzo Command, Local Business Lab, Mail/Admin Desk, E-Commerce Studio, Tool Vault, Learning Core, Builder/Code Bay, Approval Gate, and System/Data Core.

v1.9A refines the floor with CSS-only spatial room styling, worker avatars, status lights, and a brighter operations-room visual language. It does not add a rendering engine or generated image assets.

The Agent Communications Center is an internal frontend layer. It derives messages from existing records:

- agent workspace events
- workflow runs
- agent artifacts
- approval gates
- tool execution records

User messages can be added locally in the communications stream. If the user sends an instruction to Alfonzo, the existing Command Center command path can process it. Communications never bypass Tool Access, approval gates, cost governance, or provider routing. Approval cards in the stream call the same approval endpoints used by the Approval Console.

v1.9B adds `CommandFloorV2` as the default floor surface while preserving the classic `CommandFloor` component. V2 is a frontend-only redesign with:

- far-left IDE icon rail
- Mission Control explorer tree
- top command/search pill
- central CSS isometric room canvas
- CSS-only station objects and agent workers
- right minimap/system overview rail
- bottom Terminal / Agent Comms / Event Log / Problems / Approvals panel

V2 still consumes the same data loaded by `App.tsx`. It does not add a backend model, external integration, message bus, or autonomous permission path. Missing agent data renders as muted/offline rather than fabricated activity.

Agent avatars, workflow boards, approval widgets, and terminal logs must reflect actual records. Empty or idle states should be shown honestly. Existing Command Center, Operations, Agent Hubs, Divisions, Tools & Access, Live Ops, Learning, and System panels remain available and functional.

### Feedback and Learning Loop

v0.6 adds a practical feedback loop across the operating system. It is not a vague "AI is learning" claim. The backend stores explicit feedback and turns it into concrete operational records.

Feedback records:

- `AgentFeedback`: quality feedback on a sub-agent or mission step.
- `MissionFeedback`: overall plan/run feedback.
- `LeadFeedback`: lead quality and fit feedback.
- `RecommendationFeedback`: user decisions on Boss Agent recommendations.
- `RouteFeedback`: model/provider routing quality feedback.

Learning records:

- `LearningInsight`: specific observations such as repeated strong cities, rejected categories, agent weaknesses, or route problems.
- `ScoringAdjustment`: explainable score boosts or reductions by division, city, category, or agent pattern.
- `AgentPerformanceSummary`: task counts, failures, useful feedback, negative feedback, strengths, issues, and recommended changes.

Learning endpoints:

- `POST /feedback/agent`, `GET /feedback/agent`.
- `POST /feedback/mission`, `GET /feedback/mission`.
- `POST /feedback/lead`, `GET /feedback/lead`.
- `POST /feedback/recommendation`, `GET /feedback/recommendation`.
- `POST /feedback/route`, `GET /feedback/route`.
- `GET /learning/insights`, `POST /learning/insights/generate`.
- `GET /learning/scoring-adjustments`, `POST /learning/scoring-adjustments/recalculate`, `PATCH /learning/scoring-adjustments/{adjustmentId}`.
- `GET /learning/agent-performance`, `POST /learning/agent-performance/recalculate`.

The Opportunity Scoring Engine applies active scoring adjustments with a visible reason. Alfonzo should check learning insights before recommending top actions, deprioritize patterns the user repeatedly rejects, and prefer patterns the user marks useful or high-potential. The frontend Learning Center shows insights, scoring adjustments, agent performance, route feedback, and recent feedback.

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
- Frontend should surface whether Alfonzo and each mission step used a real local model or deterministic fallback.
- Frontend should surface database health, schema version, record counts, integrity status, export/backup actions, and guarded reset controls without making data loss easy.

### Approval Gates

Approval gates protect irreversible, costly, public, regulated, reputation-impacting, or potentially destructive actions. The UI must keep these gates visible and enforce them before execution.

## Mission Flow

1. User command: the user gives Alfonzo a high-level goal in Command Center.
2. Classification: Alfonzo detects division, intent, workflow, required agents, required tools, risk, approval requirements, blockers, and next action.
3. Tool check: the backend records tool access decisions before running work.
4. Mission creation: Alfonzo creates a mission plan when useful and safe.
5. Assignment: steps are assigned to sub-agents with runtime/model routing and tool requirements.
6. Approval check: the system creates approval gates before risky or external-facing execution.
7. Execution: safe local planning, research, scoring, drafting, ranking, and logging run through the backend.
8. Completion/review: completed, failed, rejected, blocked, or approval-paused work remains visible for review.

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

## Execution Intelligence

v0.8 adds an execution control and observability layer above the Model Router and Agent Execution Layer.

Backend responsibilities:

- Store `ExecutionSettings` for economy, balanced, high_intelligence, local_only, fallback_only, and custom modes.
- Keep balanced mode conservative for a 16GB MacBook: Alfonzo and Critic may use Ollama, while high-volume operational steps remain deterministic by default.
- Check Ollama health honestly and classify local model metadata, including estimated speed and hardware fit.
- Benchmark one local model at a time with a tiny prompt, and benchmark all models only when explicitly requested.
- Return `ExecutionStatus` with active executions, recent real-model count, recent fallback count, timeout count, failure count, average duration, warnings, and recommended mode.
- Store `AgentExecutionResult` records with execution mode, selected provider/model, fallback reason, route reason, setting influence, duration, timeout, and output preview.
- Prevent excessive local-model concurrency and fall back clearly when the machine is overloaded.

The frontend `Execution Control Center` shows current mode, Alfonzo provider/model status, Ollama health, model list, execution counters, warnings, optimization recommendations, role-specific provider/model settings, toggles, timeouts, reset defaults, machine optimization, and model benchmarking.

Execution mode is not authorization. A step using `real_model` still cannot send emails, contact businesses, publish, spend money, execute trades, delete files, or change production settings without an approval gate.

## Autostart

Future open-at-login support should use the official Tauri autostart plugin. Autostart must be optional, user-controlled from a settings surface, and disabled by default.

## Autonomous Run Mode

v1.1 adds an operating loop surface around Alfonzo. The loop is still supervised and guardrail-bound: pressing Run creates an `AutonomousRunCycle`, performs preflight checks, selects enabled safe routines, creates local missions, dispatches safe sub-agent work, records results, and summarizes what happened.

Default safe routines:

- System Health Review.
- Tool Access Review.
- Learning Insight Review.
- Market Trend Scan.
- Florida Opportunity Scan.
- Pending Approval Review.
- Database Backup Reminder.

Disabled-by-default routines include Codebase Improvement Review, Email Draft Routine, E-Commerce Routine, and Content Creation Routine. These either need integrations that are not ready yet or can affect external systems, reputation, files, or money. If enabled, unsafe routines must create approval gates before execution.

Autonomous run mode is not a scheduler yet. It is a manual Run/Pause/Stop/Resume control layer that prepares the future scheduler while keeping the user in charge of risky decisions.

## Provider Upgrade

The OpenAI Cloud Provider is represented as an optional configurable provider. The backend reads `OPENAI_API_KEY` from the environment first and can also read a local macOS Keychain key. API keys are not stored in SQLite or exported.

Alfonzo can prefer a higher-capability cloud model for executive planning, complex orchestration, strategic review, and final summaries only when:

- `OPENAI_API_KEY` is present.
- OpenAI provider settings are enabled.
- Cloud use for Alfonzo is explicitly allowed.
- Execution mode is not `local_only` or `fallback_only`.

If cloud is unavailable or disabled, Alfonzo uses Ollama when local settings permit it, then deterministic fallback if needed. High-volume sub-agents remain deterministic/local by default unless the user explicitly enables broader cloud routing. The router must record why cloud, local, or fallback was selected.

## Mail / Admin Division

v1.2 adds the Mail / Admin division as the first practical admin-labor reducer. It is draft-first and approval-first.

Agents:

- Mail Triage Agent: classifies message summaries, urgency, category, and action requirements.
- Inbox Summary Agent: produces practical inbox briefs.
- Email Draft Agent: creates local reply drafts.
- Follow-Up Agent: prepares follow-up reminders.
- Admin Task Agent: creates local admin tasks and reminders.
- Outreach Review Agent: reviews outbound copy for tone and risk.
- Mail Risk / Compliance Agent: blocks unsafe sending and sensitive external actions.

Current provider behavior:

- Gmail provider status reports `not_configured` without `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
- With credentials but no local OAuth token, Gmail status reports `needs_auth`.
- After OAuth, Gmail status reports `connected` and enables limited recent message reads plus Gmail draft creation.
- OAuth tokens are stored outside SQLite in a gitignored local token file by default.
- Local/sample message summaries, local drafts, and local admin tasks still work without Gmail.

Mail/Admin workflow:

1. Alfonzo starts Mail/Admin Review.
2. Mail Triage Agent reviews sample/manual/provider message summaries.
3. Inbox Summary Agent summarizes important items.
4. Admin Task Agent creates local tasks.
5. Email Draft Agent creates local drafts.
6. Mail Risk / Compliance Agent reviews risk.
7. Alfonzo summarizes messages, drafts, tasks, and approvals.

Sending remains blocked unless a draft has a Gmail provider draft id, an approved approval gate, and a connected provider. Delete, archive, label, forward, and automatic sending are not implemented.

v1.8 adds Mail/Admin Review Pipeline artifacts: inbox summary, action item list, admin task list, email draft batch, QA report, risk review, Alfonzo review, and learning summary. These artifacts feed Agent Hubs and Learning Memory.

## E-Commerce Division

v1.3 adds E-Commerce as a first-class division, not a separate command surface. Alfonzo Command Center remains the primary entry point. E-Commerce requests route to an E-Commerce Opportunity Scan when the user mentions Etsy, Printify, Shopify, dropshipping, POD, merch, listing drafts, digital products, or product research.

Agents:

- E-Commerce Product Trend Scout.
- Niche Validation Agent.
- AI Dropshipping Research Agent.
- Printify Product Concept Agent.
- Etsy Listing Draft Agent.
- Shopify Store Planning Agent.
- E-Commerce Pricing Agent.
- SEO Tags Agent.
- IP / Trademark Risk Agent.
- E-Commerce Critic Agent.

Persisted records:

- product ideas
- niches
- product concepts
- listing drafts
- pricing analyses
- IP/trademark heuristic reviews
- workflow runs
- E-Commerce feedback

The division uses draft-safe tools for local research, idea generation, listing drafts, pricing estimates, SEO tags, and heuristic IP review. Live Etsy, Shopify, Printify, supplier, payment, ad, order, sample, and marketplace publishing tools remain not configured or blocked. Any future live action must pass through Tool Access and Approval Gates.

## Design Constraints

- Keep the UI truthful about connection state.
- Preserve local workflows before adding external execution.
- Prefer narrow typed modules over broad implicit behavior.
- Never bypass guardrails for speed.

## Slack + Kanban Coordination Layer

v2.0 adds Slack as a coordination provider, not an unrestricted action executor.

Backend modules:

- `backend/app/slack_provider.py`: env-only Slack token detection, auth test, channel listing, message posting, approval/event mirroring helpers, inbound command recording, and Socket Mode status stub.
- `backend/app/storage.py`: SQLite-backed Slack metadata records and internal Kanban board/card records.
- `backend/app/main.py`: `/slack/*` and `/kanban/*` endpoints.

Persisted metadata:

- Slack provider status snapshots.
- Slack channel mappings.
- Slack outbound/inbound message records.
- Slack command records.
- Internal Kanban boards and cards.

Not persisted:

- Slack bot tokens.
- Slack app tokens.
- Slack signing secrets.

Slack posting requires a configured bot token and enabled channel mapping. Mission Control does not auto-create channels, invite users, delete Slack messages, alter workspace settings, or execute unsafe commands from Slack. Kanban remains local-first; Slack sync mirrors card summaries only when configured.
## v2.1 Production Readiness Layer

Mission Control now exposes two read-only aggregation endpoints:

- `/operations/live-summary`: active run state, workflows, agents, artifacts, approvals, Kanban status, Slack/Gmail/OpenAI status, budget status, tool highlights, warnings, and operator actions.
- `/system/production-readiness`: backend/database/migration status, provider setup, cost governance readiness, approval readiness, local runtime path safety, deployment blockers, and next steps.

Slack/Kanban remains local-first and approval-safe. Slack tokens are read from environment variables only. Channel mappings are persisted, but token values are not. Slack failures are recorded and returned as clean setup blockers instead of crashing workflows or Run Mode.
