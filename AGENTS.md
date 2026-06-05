# AGENTS.md

Instructions for Codex and future coding agents working in this repository.

## Project Vision

Mission Control is a local desktop AI command center for supervised autonomous workflows. It is not a toy chatbot and should not become fake demo theater. The product goal is a Jarvis-style cockpit with the Boss Agent role run by the Alfonzo persona, specialized sub-agents, local memory, mission queues, approvals, logs, service health, guarded execution, and local backend orchestration.

The current app is a Tauri + React + TypeScript macOS desktop app. The UI is local-first today and will later connect to a local backend agent server that brokers tools, long-running jobs, credentials, local models, browser/computer control, automations, commerce workflows, local business lead workflows, news monitoring, finance monitoring, and Codex-powered build tasks.

## Current Architecture

- Desktop shell: Tauri v2.
- Frontend: React + TypeScript + Vite.
- Styling: CSS with Tailwind v4 imported through `src/styles/globals.css`.
- State: React state in `src/App.tsx`.
- Frontend persistence: browser `localStorage` via `src/utils/storage.ts`.
- Backend persistence: SQLite via `backend/app/database.py`, `backend/app/migrations.py`, and `backend/app/storage.py`.
- Domain types: `src/types/mission.ts`.
- Agents: seed registry in `src/data/seedAgents.ts`.
- Service stubs: `src/services/*`.
- Local backend: `backend/` FastAPI app with SQLite persistence.
- Autonomous orchestrator: backend mission planning, step assignment, safe-step execution, approval gates, run history, and Boss Agent summaries.
- Agent Runtime + Model Router: backend divisions, runtime profiles, model provider stubs, route decisions, and no-call deterministic fallbacks.
- Feedback + Learning Loop: backend feedback records, learning insights, scoring adjustments, agent performance summaries, and route feedback influence.
- Real Agent Execution Layer: Ollama-backed local execution, deterministic fallback, explicit execution records, and execution-mode transparency.
- Doctrine docs: `docs/*`.

The local backend agent server is the execution foundation. React must continue to work when it is offline and should not call real external APIs directly.

## Development Commands

Run the desktop app:

```bash
npm run tauri dev
```

Run the local backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8765
```

Run the frontend dev server only:

```bash
npm run dev
```

Build and type-check:

```bash
npm run build
```

Preview the built frontend:

```bash
npm run preview
```

Validate before handoff:

```bash
npm run build
npm run tauri dev
python3 -m py_compile backend/app/*.py
python3 backend/scripts/smoke_test.py
```

`backend/scripts/smoke_test.py` checks the safe backend surface on `http://127.0.0.1:8765`, including health, database status, integrity, execution status, Alfonzo status, tools, Command Center, Run Mode, Mail/Admin, E-Commerce, Florida workflow, and Ollama health. It must remain safe-only.

## Development Rules

- Do not remove existing functionality unless explicitly asked.
- Preserve local state behavior, mission workflows, approvals, logs, memory, Alfonzo assessments, service health, system status, guardrails, business opportunity scanning, and integration panels.
- Preserve the distinction between role and persona: user-facing text should show `Alfonzo - Boss Agent` where appropriate. Boss Agent is the role; Alfonzo is the persona.
- Preserve the feedback and learning loop. Do not remove feedback controls, learning insight generation, scoring adjustments, route feedback, or agent performance summaries.
- Keep all irreversible, external-facing, reputation-impacting, paid, destructive, legally sensitive, or financially sensitive actions behind approval gates.
- Do not connect real external APIs unless explicitly requested.
- The frontend must remain functional if the backend is offline.
- Preserve execution-mode honesty. Do not imply a real model ran when the result came from deterministic fallback or placeholder logic.
- Preserve Alfonzo runtime status consistency. `/alfonzo/status` is the source of truth for current execution mode, selected provider/model, provider health, fallback state/reason, cloud/local allowance, and last execution metadata.
- `fallback_only` mode must force deterministic fallback everywhere. Treat fallback as test/offline/emergency continuity, not the normal target when a real provider is configured.
- `local_only` mode must block cloud providers. OpenAI/cloud routing requires explicit settings plus `OPENAI_API_KEY` or the macOS Keychain OpenAI key.
- Do not store OpenAI API keys or other secrets in SQLite, localStorage, exports, docs, or source files.
- Preserve app-level cost governance. OpenAI project budget alerts are not hard stops; Mission Control must check its own cost settings before cloud execution.
- Preserve Live Pilot behavior. `live_pilot` is the low-cost default for early real operations: Alfonzo may use OpenAI for compact executive tasks, Critic/Risk may use OpenAI only when needed, and high-volume sub-agents must stay deterministic/local unless explicitly allowlisted. Keep the default daily `$1.00`, monthly `$20.00`, per-run `$0.05`, max 3 cloud calls per run, and max 5 cloud calls per cycle unless the user asks to change them.
- Preserve Agent Hubs and workflow engine behavior. Agent workspace status, events, artifacts, workflow templates, workflow runs, QA/review steps, approval gates, and learning summaries are durable operational records and must not be replaced with fake UI-only activity.
- Preserve artifact guardrails. Artifact approval means internal review, not permission to send, publish, deploy, buy, spend, contact, or make destructive changes.
- Preserve ModelRoleConfig routing. Do not hardcode one model everywhere.
- Preserve Real Data Mode and source labels. Do not silently convert sample/placeholder data into real evidence.
- Preserve Live Operations Setup and Approval Console behavior. Guided Live should make OpenAI primary for Alfonzo only when configured, enabled, role-mapped, and budget-allowed; dangerous actions still require approval.
- Preserve SQLite-backed backend persistence. Do not replace durable storage with in-memory state for persisted backend records.
- Backend endpoints must preserve guardrails: no sends, trades, publishing, purchases, or paid API calls without explicit approval.
- Market trend and local business research must remain research-only and draft-only. Public RSS reads are acceptable with conservative timeouts; aggressive scraping is not.
- Florida Business Intelligence work is limited to Jacksonville, Tallahassee, Orlando, Tampa, or explicitly selected future markets. It may discover, classify, audit homepages, score, learn, and draft locally. It may not contact businesses.
- Do not place secrets or credentials in React state, source files, or localStorage.
- Keep service integrations behind typed adapter modules in `src/services`.
- Prefer adding focused modules over growing `App.tsx` indefinitely.
- Keep TypeScript strictness clean. Do not bypass errors with broad `any`.
- Keep UI state deterministic and inspectable.
- Keep the UI impressive but operationally honest: if an integration is not connected, say so.
- Do not fake live execution. Use local mock or seed data only when it clarifies the interface before real integrations exist.

## Coding Standards

- Use TypeScript interfaces and union types for domain concepts.
- Keep mission status transitions explicit.
- Every mission action should produce a timestamped activity log entry.
- Use small React components with clear props.
- Keep dangerous actions visually and functionally separated.
- Prefer service health values of `connected`, `disconnected`, or `not_configured`.
- New integrations should start with health/status and only later add execution methods.
- Keep local persistence backward-compatible when possible.
- Keep backend migration behavior idempotent. Do not duplicate seeded defaults across restarts.
- Do not store secrets, API keys, tokens, or mailbox credentials in SQLite exports, backups, localStorage, or checked-in files.

## Backend Persistence

- Default SQLite path: `backend/data/mission_control.db`.
- Override path with `MISSION_CONTROL_DB_PATH`.
- Startup must initialize the database, apply pending migrations, seed required defaults, and log schema version plus warnings.
- Seed defaults must be stable and non-duplicating for:
  - agents
  - divisions
  - agent runtime profiles
  - model providers
  - execution settings
- Preserve compatibility through `backend/app/storage.py`. Route handlers should keep calling storage methods; storage owns the SQLite implementation details.
- Export, backup, reset, and integrity-check operations are part of the product surface now. Do not remove them.
- Reset operations must require the exact confirmation string `RESET MISSION CONTROL LOCAL DATA`.
- Backup and export flows must avoid secrets or credentials.

## Persistence Validation

Minimum backend persistence validation before handoff:

```bash
python3 -m py_compile backend/app/*.py
```

Then verify this sequence:

1. Start the backend.
2. Create a mission plan.
3. Run safe orchestrator steps.
4. Submit at least one feedback record.
5. Generate a learning insight.
6. Restart the backend.
7. Confirm those records still exist through API reads.

## Guardrails

Explicit user approval is required before:

- Executing trades.
- Posting e-commerce listings.
- Sending emails or messages.
- Spending money.
- Deleting files.
- Changing production settings.
- Publishing content.
- Using paid APIs.
- Making purchases.

Low-risk actions may be autonomous when local-only:

- Drafting missions.
- Summarizing local or fetched information.
- Classifying tasks.
- Updating local logs.
- Creating draft plans.
- Preparing content without sending, publishing, buying, deleting, or executing.
- Creating outreach drafts that cannot be sent without approval.

## Local Business Opportunity Scanner

The local business scanner workflow is a future revenue workflow. Alfonzo should break a high-level goal into missions for Local Business Scout, Web Audit Agent, Social Media Audit Agent, Offer Strategy Agent, Outreach Agent, and Mail Agent. Mail Agent may draft and queue, but it may not send emails or messages without explicit approval.

Market Trends Agent should classify opportunity categories, score them, and let Alfonzo create missions only for worthwhile opportunities based on practicality, likely profit, execution difficulty, and risk.

## Florida Business Intelligence Engine

The Florida Business Intelligence Engine is the first serious local-business prospecting layer. It targets Jacksonville, Tallahassee, Orlando, and Tampa. It should discover or accept lead candidates, label source type (`placeholder`, `manual`, `imported`, `live_researched`), classify digital presence, audit a homepage only when a website is present, evaluate no-website opportunities, generate service offers, draft outreach, score opportunities, record outcomes, and store lessons.

Core agents:

- Florida Local Business Scout.
- Digital Presence Detective.
- Website Audit Agent.
- No-Website Opportunity Agent.
- Social Media Audit Agent.
- Offer Strategy Agent.
- Outreach Draft Agent.
- Learning Memory Engine.

The scoring engine should account for website weakness, city fit, category fit, social and Google Business weakness, contact/booking funnel weakness, clear offer availability, estimated value, outreach difficulty, competition, confidence, and risk. Outreach remains draft-only until explicit user approval.

## Autonomous Mission Orchestrator

The backend orchestrator lets Alfonzo create mission plans from high-level goals, split them into ordered sub-agent steps, track dependencies, run safe local research/drafting/scoring steps, pause at approval gates, record activity logs, and produce final Boss Agent summaries.

Allowed automatic orchestration includes planning, trend research, lead organization, placeholder/manual/imported lead analysis, homepage-only website audits, digital presence scoring, no-website scoring, offer generation, draft-only outreach, ranking, learning memory updates, activity logging, mission creation, and sub-agent assignment.

The orchestrator must pause before emails, DMs, social posting, e-commerce posting, spending, trades, domain purchases, paid APIs, file deletion, contacting real people, publishing, or production-setting changes.

## Runtime QA and Repair Rules

- Keep backend port references standardized to `8765`.
- If Run Mode breaks, inspect `backend/app/autonomous.py`, `backend/app/orchestrator.py`, `backend/app/agent_executor.py`, `backend/app/runtime.py`, `backend/app/execution_intelligence.py`, `backend/app/tools.py`, and `backend/app/command_center.py` together. Runtime bugs often come from stale assumptions between those layers.
- Safe routines must check Tool Access before execution and record blocked or approval-required decisions.
- Do not leave run cycles or mission steps permanently `running`; complete, pause, fail, or time them out with a clear reason.
- Frontend panels should refresh execution settings, execution status, model providers, and Alfonzo status after settings updates or backend reconnects.
- Backend errors should use the JSON shape `{ error, message, code, details, recommendedAction }` where practical.

## Divisions and Model Routing

Mission Control is a multi-division operating system. Florida local business intelligence is only one division, not the whole product.

Default divisions are Local Business, E-Commerce, Content Creation, Market Intelligence, Builder / Coding, Finance Watcher, Automation, and Memory / Learning, plus Command for Alfonzo and risk review.

Every agent should have a runtime profile that defines its division, preferred provider/model, fallback provider/model, task types, autonomy level, max risk without approval, tool permissions, memory access, cost sensitivity, and enabled state. The Model Router must never silently escalate to paid/cloud providers. If a preferred provider is not connected or configured, route to deterministic local fallback and log the decision.

## Real Agent Execution

v0.7 adds a real Agent Execution Layer.

- Ollama is the first real local model provider.
- Health checks and model discovery must work even when generation fails.
- Execution records must say whether the result came from `real_model`, `deterministic_fallback`, `placeholder`, or `failed`.
- Alfonzo and selected reasoning agents may use Ollama when it is healthy.
- High-volume operational steps may stay deterministic by default if that keeps workflows usable on local hardware.
- Do not add paid/cloud model calls in this phase.

## Execution Intelligence and Provider Controls

v0.8 adds the Execution Control Center and backend execution intelligence layer. Future coding agents must preserve this behavior:

- `ExecutionSettings` controls economy, balanced, high_intelligence, local_only, fallback_only, and custom modes.
- `ExecutionStatus` reports current mode, Ollama status, available models, active execution count, recent real-model/fallback/timeout/failure counts, average duration, warnings, and recommended changes.
- The Model Router must consider execution settings, agent role, provider health, model availability, route feedback, recent timeout pressure, risk, cost sensitivity, and hardware fit.
- The Agent Executor must record duration, timeout, execution mode, fallback reason, route reason, setting influence, selected provider/model, status, and output preview.
- Deterministic fallback is a first-class safety and reliability feature. Do not remove it.
- On a 16GB MacBook, balanced mode should keep Alfonzo and Critic eligible for Ollama while operational/high-volume agents remain deterministic by default.
- Benchmarking must use tiny prompts and must not stress the machine.

Execution mode is not permission. Even `real_model` output must remain subject to approval gates for external-facing, paid, destructive, financial, reputational, legal, or production actions.

## Feedback and Learning Loop

v0.6 adds real local improvement mechanics. Future coding agents must keep this practical and auditable.

Feedback surfaces:

- Mission plan feedback: excellent, useful, not useful, failed, too manual, too risky.
- Mission step / agent feedback: excellent, useful, not useful, wrong, risky, low quality.
- Lead feedback: good lead, bad lead, contact later, high potential, low budget, bad fit, wrong category, duplicate, too risky, not enough info.
- Boss Agent recommendation feedback: accepted, rejected, modified, ignored.
- Model route feedback: good route, bad route, too expensive, too weak, too slow, failed.

Learning outputs:

- `LearningInsight` records must be specific and useful.
- `ScoringAdjustment` records must explain why a score changed.
- `AgentPerformanceSummary` records must summarize quality, failures, strengths, common issues, and recommended changes.

Do not claim hidden intelligence. The learning loop uses local records, feedback, outcomes, and deterministic analysis unless a future configured provider is explicitly added behind guardrails.

## Future Integration Direction

When adding real autonomy, route all execution through the local backend agent server. The backend should own credentials, tool execution, filesystem boundaries, queue workers, audit events, approval enforcement, email send queues, lead discovery integrations, and marketplace/finance controls. The React app should remain the cockpit: command intake, mission review, approvals, logs, memory, leads, and status.

Future optional autostart/open-at-login support should use the official Tauri autostart plugin. Autostart must be optional, user-controlled from settings, and disabled by default.

## Unified Command Center and Tools

v1.0 makes Alfonzo Command Center the primary entry point. Future coding agents should keep this operating model:

- The user starts with Alfonzo, not scattered workflow buttons.
- Alfonzo classifies intent, chooses a division, selects a workflow, checks tool access, creates a mission plan when appropriate, and asks for approval only when required.
- Existing panels remain available, but they are grouped under Command Center, Operations, Divisions, Tools & Access, Learning, and System.
- Duplicate command inputs must be clearly labeled as secondary/testing/dev surfaces.

The Tool Access Framework is the backend authority for what agents can actually use. Preserve these concepts:

- `ToolDefinition`: what the tool is, risk, status, approval rules, and whether it is read-only, draft-only, external-facing, paid, destructive, or credential-gated.
- `ToolPermission`: which agent/division can read, draft, write, or execute with the tool.
- `ToolAccessDecision`: why a request was allowed, blocked, or approval-required.
- `ToolExecutionRecord`: what tool action was attempted and how it ended.

Agents may use deterministic local reasoning, SQLite, safe RSS reads, homepage-only website fetches, and local Ollama when configured. Agents may draft outreach, content, and commerce assets only as local drafts. Email sending, social posting, marketplace publishing, trading execution, paid API use, purchases, destructive actions, and production changes remain blocked or approval-gated.

## Spatial Command Floor UI

v1.9 makes Command Floor the default landing view. Preserve it as a visual cockpit over real records:

- Use existing backend records: agent workspaces, workspace events, artifacts, workflow runs, approvals, tool access decisions, tool executions, route decisions, live/source readiness, and system status.
- Do not fabricate agent activity, XP, workflows, tool connections, or approvals for visual effect.
- If no data exists, show idle/empty states honestly.
- Keep Command Center, Operations, Agent Hubs, Divisions, Tools & Access, Live Ops, Learning, and System available.
- Use CSS/React for the spatial floor; do not add image generation, copied assets, or heavy 3D dependencies for this UI layer.
- v1.9A adds Agent Communications Center. Messages are internal app communication records derived from workspace events, artifacts, workflow runs, tool executions, and approvals unless a backend message model is explicitly added later.
- A user message to Alfonzo may be routed through the normal Command Center path. A user message to an agent must not bypass Tool Access, cost checks, provider routing, or approval gates.
- Approval cards in communications must use the same approval endpoints and rules as the Approval Console.
- v1.9B adds `CommandFloorV2` as the default floor and keeps the classic floor as fallback. V2 is React/CSS only: no image generation, external image assets, WebGL, or heavy 3D dependency.
- V2 uses a Sims IDE Explorer layout: icon rail, explorer tree, central CSS room, right overview rail, and bottom terminal. Keep it fed by real app data and show muted/offline states when data is absent.

## Autonomous Run Mode and Provider Upgrade

v1.1 adds a manual autonomous operating loop. Preserve these records and endpoints when changing the backend:

- `AutonomousRunState`: global Run/Pause/Stop/Resume state.
- `AutonomousRunCycle`: one Alfonzo operating cycle with selected divisions, missions created, steps run, approvals created, findings, learning summary, and next actions.
- `AutonomousRoutine`: configurable safe or approval-gated routine definitions.
- `OpenAIProviderSettings`: cloud provider settings without API keys.
- `MailDraftTask` and `AdminTask`: future draft/admin work records.

Pressing Run must execute only safe routines by default. System health, tool review, learning review, market trend scans, Florida opportunity scans, pending approval review, and backup reminders may run. Codebase improvement, email/admin, e-commerce, and content routines remain disabled or approval-gated until their divisions are ready.

OpenAI provider support must use `OPENAI_API_KEY` from the environment or macOS Keychain through the local backend helper. Never store API keys, tokens, or mailbox credentials in SQLite, exports, docs, localStorage, or frontend state. Do not make cloud calls unless the provider is explicitly enabled and allowed by settings. If cloud is unavailable, route Alfonzo to Ollama or deterministic emergency fallback and show the reason.

Codebase improvement is suggestion-only in v1.1. Do not let Alfonzo modify files, run Codex, delete files, commit, or push automatically. Those actions require explicit user approval.

## Mail / Admin Draft Integration

v1.2 adds the Mail / Admin division. Preserve these rules:

- Gmail/mail provider status is `not_configured` by default, `needs_auth` when credentials exist but OAuth is incomplete, and `connected` only after local OAuth succeeds.
- Local/sample message summaries, local drafts, and local admin tasks can work without Gmail.
- Do not read a real mailbox unless Gmail OAuth is explicitly configured and connected.
- Do not send, forward, archive, label, delete, or reply externally without approval.
- Do not store OAuth secrets, access tokens, refresh tokens, mailbox credentials, or API keys in SQLite or frontend local storage.
- Gmail OAuth tokens must live in macOS Keychain or a gitignored local token file such as `backend/data/secrets/gmail_token.json`.
- Gmail read access must stay limited to recent message summaries/details. Do not fetch huge mailbox history.
- Gmail draft creation is allowed after OAuth. Sending requires a Gmail provider draft id, an approved approval gate, and a separate user-triggered send-approved action.
- Gmail delete, archive, label, forward, and automatic send behavior are disabled.

Mail/Admin agents include Mail Triage Agent, Email Draft Agent, Follow-Up Agent, Admin Task Agent, Inbox Summary Agent, Outreach Review Agent, and Mail Risk / Compliance Agent. Keep their work draft-first and local unless a future secure provider layer is added.

## E-Commerce Division Foundation

v1.3 adds E-Commerce as a first-class division behind Alfonzo Command Center. Do not add a separate primary command box for commerce. Alfonzo should classify commerce goals and route them into E-Commerce Opportunity Scan.

Preserve these E-Commerce records:

- `EcommerceProductIdea`
- `EcommerceNiche`
- `ProductConcept`
- `ListingDraft`
- `PricingAnalysis`
- `IPRiskReview`
- `EcommerceWorkflowRun`
- `EcommerceFeedback`

Preserve these agent/tool boundaries:

- E-Commerce agents may research, score, draft, estimate, tag, and run heuristic IP reviews.
- Etsy, Shopify, Printify, supplier, payment, ad, order, sample, and publishing actions are not connected.
- IP/trademark review is not legal advice.
- Publishing, live product creation, store changes, supplier contact, ads, orders, samples, paid APIs, purchases, and spending money require approval before any future integration can act.
- E-Commerce records must persist in SQLite and must not be reduced to localStorage or in-memory-only state.

## Slack Agent Command Center + Kanban

v2.0 adds Slack as an internal coordination provider.

Required boundaries:

- Slack tokens must come from environment variables such as `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`, and `SLACK_SIGNING_SECRET`; never store them in SQLite.
- Slack channel mappings must be explicit. Do not auto-create channels, invite users, delete messages, or change workspace settings.
- Slack agent updates and Kanban syncs are internal coordination messages only.
- Slack approval cards mirror approval gates and do not bypass Mission Control approval checks.
- Slack commands may be recorded and classified, but unsafe commands must be blocked or approval-gated.
- Do not use Slack to contact external leads/customers, send email, publish listings, spend money, trade, or perform destructive actions.

Default Kanban behavior:

- A local `mission-control-board` is seeded if no Kanban board exists.
- Cards are local SQLite records by default.
- Syncing a card to Slack requires `SLACK_BOT_TOKEN` and an enabled `kanban` channel mapping.

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **mission-control** (6159 symbols, 28520 relationships, 190 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> If any GitNexus tool warns the index is stale, run `npx gitnexus analyze` in terminal first.

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `gitnexus_impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `gitnexus_detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `gitnexus_query({query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `gitnexus_context({name: "symbolName"})`.

## Never Do

- NEVER edit a function, class, or method without first running `gitnexus_impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `gitnexus_rename` which understands the call graph.
- NEVER commit changes without running `gitnexus_detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/mission-control/context` | Codebase overview, check index freshness |
| `gitnexus://repo/mission-control/clusters` | All functional areas |
| `gitnexus://repo/mission-control/processes` | All execution flows |
| `gitnexus://repo/mission-control/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->

## v2.1 Production Readiness Notes

- Slack is an internal coordination surface only. Tokens are environment/keychain-only and are never stored in SQLite or shown in the frontend.
- Slack agent updates are filtered by importance and channel mapping controls to avoid spam.
- Slack approval cards can mirror approval gates, but posting a card does not execute the underlying action.
- Kanban cards are local operational records and can link workflows, artifacts, approvals, and assigned agents.
- `/operations/live-summary` is the preferred compact operator view for current run state, active agents, approvals, Slack/Gmail/OpenAI status, budget status, and recommended actions.
- `/system/production-readiness` reports setup blockers before hosted or production-like use.
