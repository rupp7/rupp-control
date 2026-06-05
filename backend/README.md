# Mission Control Backend

Local FastAPI backend foundation for Mission Control.

This server is intentionally local-first and guarded. It does not call paid APIs, send emails, execute trades, post listings, or publish content. The Market Trends Agent can attempt conservative public RSS reads with a timeout and falls back to deterministic local placeholder trend items if fetching is unavailable.

The Florida Business Intelligence Engine is research-only. It can create local Florida lead records, classify digital presence, audit one public homepage with a timeout, evaluate no-website opportunities, generate offers, draft outreach, score leads, and store learning notes. It cannot contact businesses.

The Autonomous Mission Orchestrator lets Alfonzo - Boss Agent create ordered mission plans, assign sub-agent steps, run safe local steps, pause at approval gates, store run history, and summarize results.

The Agent Runtime Layer and Model Router define divisions, agent runtime profiles, model provider strategies, and route decisions. Ollama is the first real local model provider in this phase. Paid/cloud model calls are still disabled.

v0.6 adds a Feedback + Learning Loop. The backend stores explicit user feedback on agents, missions, leads, recommendations, and model route decisions. It generates concrete learning insights, recalculates explainable scoring adjustments, and summarizes agent performance without making external model calls.

v0.7 adds a Real Agent Execution Layer. The backend can:

- check Ollama health
- list local Ollama models
- execute selected agent tasks through Ollama
- fall back cleanly to deterministic local execution
- record whether each execution was `real_model`, `deterministic_fallback`, `placeholder`, or `failed`

v1.0 adds the Unified Command Center and Tool Access Framework. Alfonzo is the main command entry point. The backend now classifies high-level commands, routes them to a division/workflow, checks tool access, creates mission plans when safe, and records tool decisions/executions.

v1.4A is a stabilization milestone. It adds a shared Alfonzo status endpoint, tighter Run Mode/tool-access checks, clearer JSON error responses, and smoke-test tooling so runtime/provider settings can be verified consistently across Command Center, Model Router, Agent Executor, Run Mode, and frontend status panels.

v1.5 adds OpenAI primary execution governance. OpenAI can become the primary provider for Alfonzo and high-value reasoning only when `OPENAI_API_KEY` is present, the provider is enabled in Mission Control, the role-based model config selects OpenAI, execution mode permits cloud, and app-level cost governance allows the call. Ollama/local secondary routes and deterministic fallback remain available for offline, smoke-test, provider failure, and emergency continuity.

## Setup

From the project root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8765
```

Health check:

```bash
curl http://127.0.0.1:8765/health
```

Standard local launch sequence:

1. Start the backend on port `8765`.
2. Start the desktop app with `npm run tauri dev` from the project root.
3. Open Execution Control Center and confirm the intended execution mode.
4. Check Alfonzo Command Center for provider/model/fallback status.
5. Run the smoke test before handoff.

Smoke test:

```bash
python3 backend/scripts/smoke_test.py
```

The smoke test exercises safe backend paths only. It does not send email, publish listings, post externally, trade, spend money, or delete data.

## Ollama

Default Ollama base URL:

```bash
http://localhost:11434
```

Run Ollama separately, for example:

```bash
ollama serve
```

Confirm health:

```bash
curl http://127.0.0.1:8765/providers/ollama/health
curl http://127.0.0.1:8765/providers/ollama/models
```

Test a direct local generation:

```bash
curl -X POST http://127.0.0.1:8765/providers/ollama/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Reply with one short sentence confirming local model execution."}'
```

Test Alfonzo through the real execution layer:

```bash
curl -X POST http://127.0.0.1:8765/agents/execute \
  -H "Content-Type: application/json" \
  -d '{"agentName":"Alfonzo - Boss Agent","division":"Command","taskType":"health_check","prompt":"State the highest-signal next action for Mission Control in one short paragraph.","riskLevel":"low","requiredCapabilities":["reasoning"]}'
```

If Ollama is healthy and fast enough, the response shows `executionMode: "real_model"`. If not, it falls back and records `executionMode: "deterministic_fallback"` plus the reason.

## Endpoints

- `GET /health`
- `GET /agents`
- `POST /boss-agent/assess`
- `POST /command-center/submit`
- `GET /alfonzo/status`
- `GET /missions`
- `POST /missions`
- `POST /orchestrator/plan`
- `POST /orchestrator/run/{missionPlanId}`
- `GET /orchestrator/runs`
- `GET /mission-plans`
- `GET /mission-plans/{missionPlanId}`
- `GET /approval-gates`
- `POST /approval-gates/{approvalGateId}/approve`
- `POST /approval-gates/{approvalGateId}/reject`
- `GET /divisions`
- `GET /agent-runtime-profiles`
- `POST /agent-runtime-profiles`
- `PATCH /agent-runtime-profiles/{profileId}`
- `GET /model-providers`
- `PATCH /model-providers/{providerId}`
- `GET /tools`
- `GET /tools/{toolId}`
- `PATCH /tools/{toolId}`
- `GET /tools/permissions`
- `PATCH /tools/permissions/{permissionId}`
- `POST /tools/check-access`
- `POST /tools/execute`
- `GET /tools/executions`
- `GET /tools/access-decisions`
- `POST /model-router/route`
- `GET /model-router/decisions`
- `GET /providers/ollama/health`
- `GET /providers/ollama/models`
- `POST /providers/ollama/generate`
- `POST /providers/ollama/benchmark`
- `POST /providers/ollama/benchmark-all`
- `GET /execution-settings`
- `PATCH /execution-settings`
- `POST /execution-settings/reset-defaults`
- `GET /execution-status`
- `POST /execution/recommend-settings`
- `POST /execution/optimize-for-machine`
- `POST /agents/execute`
- `GET /agents/executions`
- `POST /feedback/agent`
- `GET /feedback/agent`
- `POST /feedback/mission`
- `GET /feedback/mission`
- `POST /feedback/lead`
- `GET /feedback/lead`
- `POST /feedback/recommendation`
- `GET /feedback/recommendation`
- `POST /feedback/route`
- `GET /feedback/route`
- `GET /learning/insights`
- `POST /learning/insights/generate`
- `GET /learning/scoring-adjustments`
- `POST /learning/scoring-adjustments/recalculate`
- `PATCH /learning/scoring-adjustments/{adjustmentId}`
- `GET /learning/agent-performance`
- `POST /learning/agent-performance/recalculate`
- `GET /leads`
- `POST /leads`
- `GET /leads/{leadId}`
- `PATCH /leads/{leadId}`
- `POST /leads/{leadId}/digital-presence-audit`
- `POST /leads/{leadId}/audit-website`
- `POST /leads/{leadId}/no-website-opportunity`
- `POST /leads/{leadId}/generate-offer`
- `POST /leads/{leadId}/draft-outreach`
- `POST /leads/{leadId}/record-outcome`
- `GET /website-audits`
- `POST /website-audits`
- `GET /website-audits/{auditId}`
- `GET /digital-presence-audits`
- `POST /digital-presence-audits`
- `GET /market-profiles`
- `POST /market-profiles/generate`
- `GET /learning-memory`
- `POST /learning-memory`
- `POST /learning-memory/summarize-lessons`
- `GET /trends`
- `POST /trends/research`
- `GET /opportunities`
- `POST /opportunities/generate-missions`
- `POST /workflows/market-trends-scan`
- `POST /workflows/local-business-scan`
- `POST /workflows/local-business-scout`
- `POST /workflows/florida-business-intelligence-scan`

## Research Services

- `Market Trends Agent`: fetches safe RSS/fallback trend items, classifies market opportunities, scores them from 1-100, and creates research-only suggested missions for Boss Agent review.
- `Local Business Scout`: accepts a niche/category and location, creates lead research tasks, and stores placeholder/manual/live-researched lead records.
- `ResearchSource`: source abstraction for RSS/manual/placeholder sources so future integrations can be swapped in cleanly.
- `Florida Local Business Scout`: creates Florida lead candidates for Jacksonville, Tallahassee, Orlando, and Tampa with clear source labels.
- `Digital Presence Detective`: classifies website, social, Google Business, contact funnel, booking, and brand consistency status from available data.
- `Website Audit Agent`: fetches one homepage with timeout, analyzes basic SEO/conversion/contact/trust signals, and never crawls beyond the homepage in this phase.
- `No-Website Opportunity Agent`: scores businesses with missing or unknown websites and recommends starter offers.
- `Offer Strategy Agent`: turns weaknesses into website, SEO, social, review, funnel, chatbot, or maintenance offers.
- `Outreach Draft Agent`: creates draft-only outreach that requires approval before contact.
- `Learning Memory Engine`: stores outcome patterns, city/category lessons, agent notes, and scoring insights.
- `Autonomous Mission Orchestrator`: creates mission plans and runs safe sub-agent steps until completion, failure, or approval gate.
- `Agent Runtime Layer`: stores divisions and runtime profiles for choosing suitable model/provider strategies per agent.
- `Model Router`: chooses configured providers or deterministic local fallback and records route decisions.
- `Ollama Client`: checks local model health, lists installed models, and runs local text generation.
- `Agent Execution Layer`: turns route decisions into real local execution or deterministic fallback and stores `AgentExecutionResult` records.
- `Execution Intelligence`: stores execution settings, reports runtime status, benchmarks local models, recommends mode/settings changes, and keeps fallback/timeout/provider errors visible.
- `Feedback + Learning Loop`: stores user feedback, generates specific insights, recalculates scoring adjustments, summarizes agent performance, and lets route feedback influence future provider choices without bypassing cost/provider guardrails.

## Execution Modes

- `economy`: use deterministic fallback for most work; allow real local models mainly for Alfonzo and Critic when useful.
- `balanced`: default 16GB MacBook profile. Alfonzo and Critic may use Ollama; repetitive operational steps stay deterministic.
- `high_intelligence`: prefer more real local model execution when Ollama is healthy. Slower; keep concurrency low.
- `local_only`: use only Ollama/local providers and deterministic fallback. No cloud routing.
- `fallback_only`: disable model calls and use deterministic fallback only. Best for fast UI/workflow validation.
- `custom`: respect explicit provider/model/toggle/timeout settings.

Recommended local setup:

```bash
ollama serve
ollama pull llama3.1:8b
ollama pull qwen2.5-coder:7b
```

Useful checks:

```bash
curl http://127.0.0.1:8765/execution-status
curl http://127.0.0.1:8765/providers/ollama/health
curl http://127.0.0.1:8765/providers/ollama/models
curl -X POST http://127.0.0.1:8765/providers/ollama/benchmark \
  -H "Content-Type: application/json" \
  -d '{"model":"llama3.1:8b","timeoutSeconds":30}'
```

To force deterministic fallback for fast testing:

```bash
curl -X PATCH http://127.0.0.1:8765/execution-settings \
  -H "Content-Type: application/json" \
  -d '{"mode":"fallback_only"}'
```

To restore defaults:

```bash
curl -X POST http://127.0.0.1:8765/execution-settings/reset-defaults
```

Alfonzo is powered by a real local model only when an execution response shows `executionMode: "real_model"` and `selectedProvider: "ollama-local"`. If it shows `deterministic_fallback`, check Ollama health, selected model availability, timeout settings, execution mode, and fallback reason.

Alfonzo runtime status:

```bash
curl http://127.0.0.1:8765/alfonzo/status
```

Use this endpoint as the source of truth for current execution mode, selected provider/model, provider health, fallback state, fallback reason, cloud/local allowance, last execution mode, last duration, and recommended action. If different frontend panels disagree, refresh runtime status and compare against this endpoint.

This phase is research-only and draft-only. Website Audit Agent is limited to one public homepage with a timeout. Social Media Audit Agent stores public-status data only; no live social scraping is active yet.

## Command Center and Tool Access

Use the command center endpoint when the user gives a high-level goal:

```bash
curl -X POST http://127.0.0.1:8765/command-center/submit \
  -H "Content-Type: application/json" \
  -d '{"command":"Find Florida businesses that need website help."}'
```

The response includes:

- Alfonzo assessment
- detected division
- detected intent
- recommended workflow
- required agents
- required tools
- risk and approval state
- blockers
- mission plan when safe to create
- timeline of what Alfonzo checked

Tool access records explain what agents can actually use now.

Default connected or available tools:

- Deterministic Local Reasoning Tool
- Local Database Tool
- RSS / News Fetch Tool
- Website Homepage Fetch Tool
- Ollama Local Model Tool when Ollama is running

Default blocked or not-configured tools:

- Codex CLI Tool
- Email Draft Tool
- Email Send Tool
- Etsy Draft Tool
- Shopify Draft Tool
- Printify Draft Tool
- Social Media Draft Tool
- Trading Watcher Tool
- Browser Automation Tool

Check access:

```bash
curl -X POST http://127.0.0.1:8765/tools/check-access \
  -H "Content-Type: application/json" \
  -d '{"toolId":"deterministic-local-reasoning","agentName":"Alfonzo - Boss Agent","division":"Command","requestedAction":"safe_health_check","riskLevel":"low"}'
```

Execute a safe tool action:

```bash
curl -X POST http://127.0.0.1:8765/tools/execute \
  -H "Content-Type: application/json" \
  -d '{"toolId":"deterministic-local-reasoning","agentName":"Alfonzo - Boss Agent","division":"Command","requestedAction":"safe_health_check","riskLevel":"low"}'
```

## Persistence

The backend now uses SQLite at:

```bash
backend/data/mission_control.db
```

Override the database path with:

```bash
MISSION_CONTROL_DB_PATH=/absolute/path/to/mission_control.db
```

Startup behavior:

- create `backend/data/` if missing
- initialize the SQLite database
- apply pending schema migrations
- record applied migrations in `schema_migrations`
- seed required defaults without duplicating rows
- preserve existing user-modified records where reasonable

Core persistence code:

- `backend/app/database.py`
- `backend/app/migrations.py`
- `backend/app/storage.py`

Seeded defaults include:

- agents
- divisions
- agent runtime profiles
- model providers
- execution settings

SQLite persistence now covers operational memory across backend restarts, including missions, plans, steps, agent executions, route decisions, leads, audits, opportunities, feedback, learning insights, scoring adjustments, performance summaries, model benchmarks, and app settings.

Do not store secrets or API keys in this database. The export endpoint is designed for operational records only.

## Persistence Endpoints

- `GET /system/database-status`
- `GET /system/export`
- `POST /system/backup`
- `POST /system/reset-local-data`
- `GET /system/integrity-check`

`POST /system/reset-local-data` requires the exact confirmation string:

```text
RESET MISSION CONTROL LOCAL DATA
```

The reset flow can create a backup first. It reseeds required defaults after the reset.

## Backup, Export, and Integrity

Create a backup:

```bash
curl -X POST http://127.0.0.1:8765/system/backup
```

Export operational data as JSON:

```bash
curl http://127.0.0.1:8765/system/export
```

Check database status:

```bash
curl http://127.0.0.1:8765/system/database-status
```

Run integrity checks:

```bash
curl http://127.0.0.1:8765/system/integrity-check
```

Backups are stored in:

```bash
backend/data/backups/
```

## Manual Persistence Validation

Test persistence with this sequence:

1. Start the backend.
2. Create a mission plan.
3. Run safe steps.
4. Submit feedback.
5. Generate a learning insight.
6. Stop the backend.
7. Restart the backend.
8. Confirm the records still exist with `GET /system/database-status`, `GET /mission-plans`, `GET /feedback/mission`, and `GET /learning/insights`.

## Guardrails

- No emails/messages are sent.
- No trades are executed.
- No paid APIs are called.
- No Shopify, Etsy, Printify, social media posting, Google, or Yelp integrations are connected.
- Local business workflows produce placeholder or manually entered leads unless a future live-researched source is explicitly added.
- Orchestrator runs stop at approval gates before outreach, paid APIs, purchases, external posting, trades, file deletion, or production changes.
- Model providers remain stubs unless explicitly configured. The router must not silently escalate to paid/cloud model use.
- Ollama is local-only. If it is slow, unavailable, or missing a usable model, execution may fall back to deterministic local rules instead of blocking the workflow indefinitely.
- Learning insights and scoring adjustments may influence ranking and routing, but they do not authorize external action. Approval gates still control contact, publishing, paid APIs, purchases, trades, deletion, and production changes.

## Autonomous Run Mode

v1.1 adds a manual Alfonzo operating loop. Pressing Run in the frontend calls:

- `GET /autonomous/run-state`
- `POST /autonomous/run`
- `POST /autonomous/pause`
- `POST /autonomous/stop`
- `POST /autonomous/resume`
- `GET /autonomous/cycles`
- `GET /autonomous/routines`
- `PATCH /autonomous/routines/{routineId}`

Default enabled safe routines:

- System Health Review
- Tool Access Review
- Learning Insight Review
- Market Trend Scan
- Florida Opportunity Scan
- Pending Approval Review
- Database Backup Reminder

Default disabled routines:

- Codebase Improvement Review
- Email Draft Routine
- E-Commerce Routine
- Content Creation Routine

Disabled or risky routines must create approval gates before execution. The codebase improvement routine is suggestion-only and must not edit files, run Codex, commit, push, or delete files automatically.

Run Mode troubleshooting:

- If a cycle fails immediately, check `/tools/access-decisions`, `/approval-gates`, and `/alfonzo/status`.
- If a routine is skipped, inspect the required tools and tool permission records.
- If the UI still shows fallback after settings changed, refresh Execution Control Center and compare `/execution-settings`, `/execution-status`, and `/alfonzo/status`.
- `fallback_only` mode intentionally forces deterministic fallback everywhere.
- `local_only` mode blocks OpenAI/cloud routing even when `OPENAI_API_KEY` exists.
- OpenAI routing requires provider settings to be enabled, role allowance to be true, the environment key to exist, and execution mode to permit cloud.

## OpenAI Provider

OpenAI cloud support is optional, but Guided Live mode is designed to make OpenAI the primary Alfonzo provider when the key, settings, role mapping, execution mode, and cost governance all allow it. The backend reads the API key from:

```bash
OPENAI_API_KEY
```

or from macOS Keychain through the local backend keychain endpoints. Do not store the key in SQLite, localStorage, frontend state, docs, logs, or exports.

Provider endpoints:

- `GET /providers/openai/status`
- `GET /providers/openai/keychain-status`
- `POST /providers/openai/keychain`
- `DELETE /providers/openai/keychain`
- `POST /providers/openai/test`
- `PATCH /providers/openai/settings`
- `GET /providers/openai/models-config`
- `PATCH /providers/openai/models-config/{configId}`
- `GET /model-roles`
- `PATCH /model-roles/{roleId}`
- `GET /cost/settings`
- `PATCH /cost/settings`
- `GET /cost/usage`
- `GET /cost/summary`
- `POST /cost/check`
- `POST /cost/reset-local-usage-ledger`
- `GET /real-data-settings`
- `PATCH /real-data-settings`

Cloud routing is allowed only when OpenAI settings are enabled, an environment or Keychain key is present, the relevant role is explicitly allowed to use cloud, and execution mode is not `local_only` or `fallback_only`. If cloud is unavailable, the router falls back to Ollama/local or deterministic emergency fallback and records why.

OpenAI execution strategy:

- API key source: `OPENAI_API_KEY` first, then macOS Keychain if present.
- The key is never stored in SQLite, localStorage, exports, or logs.
- `fallback_only` forces deterministic local fallback and is intended for smoke tests/offline validation.
- `local_only` blocks OpenAI even when a key exists.
- Model roles control provider/model selection by task type.
- Cost governance runs before OpenAI execution and can warn, require approval, or block.
- OpenAI project budget alerts are monitoring thresholds, not hard stops. Mission Control's cost governance is the app-level guard.

Useful checks:

```bash
curl http://127.0.0.1:8765/providers/openai/status
curl http://127.0.0.1:8765/providers/openai/keychain-status
curl -X POST http://127.0.0.1:8765/providers/openai/test
curl http://127.0.0.1:8765/model-roles
curl http://127.0.0.1:8765/cost/summary
curl http://127.0.0.1:8765/real-data-settings
```

Real Data Mode:

- `real_preferred` is the default.
- Placeholder/sample data may be used only when real sources are not configured and the record is clearly labeled.
- `no_placeholder` blocks placeholder/sample workflow modes.
- Learning should treat sample/placeholder output as low-confidence and user-feedback-backed real outcomes as higher quality evidence.

## Live Operations Setup

v1.6 adds the Live Operations Setup layer. It is the bridge from development/fallback operation into monitored live-safe operation.

Endpoints:

- `GET /live-operations/settings`
- `PATCH /live-operations/settings`
- `GET /live-operations/status`
- `POST /live-operations/enable-guided-live`
- `POST /live-operations/pause`
- `GET /live-operations/source-readiness`
- `GET /operations/activity-summary`
- `GET /approvals`
- `GET /approvals/pending`
- `POST /approvals/{approvalGateId}/approve`
- `POST /approvals/{approvalGateId}/reject`

Guided Live mode:

- Enables OpenAI provider settings for Alfonzo and Critic.
- Maps Alfonzo and Critic to `gpt-5.1-mini` by default to keep the rate conservative.
- Keeps Ollama as secondary when available.
- Keeps deterministic fallback as emergency/offline/test continuity.
- Applies guarded app-level cost defaults. For low-cost live operation, use Live Pilot: daily budget `$1.00`, per-run budget `$0.05`, monthly budget `$20.00`, warning at 50%, pause/hard stop at 90%.
- Requires approvals for external-facing, paid, destructive, publishing, sending, trading, or reputation-impacting actions.

The app-level cost governor is not a replacement for OpenAI project-level budget controls. Use both.

## Cost-Optimized OpenAI Live Pilot

v1.6A adds `live_pilot` mode. This is the recommended first real OpenAI mode while the system is pre-revenue.

Live Pilot defaults:

- OpenAI is preferred for Alfonzo executive tasks only when a key is configured and the provider is enabled.
- Critic/Risk may use OpenAI only when needed and within cloud-call limits.
- Sub-agents stay deterministic/local by default; no broad cloud fanout.
- Daily budget: `$1.00`.
- Monthly budget: `$20.00`.
- Per-run budget: `$0.05`.
- Per-cycle budget: `$0.15`.
- Maximum cloud calls per run: `3`.
- Maximum cloud calls per cycle: `5`.
- Cost preview before run is enabled.
- Compact prompts and short outputs are enabled.

Enable the mode:

```bash
curl -s -X POST http://127.0.0.1:8765/live-operations/enable-live-pilot
```

Preview a run before spending:

```bash
curl -s -X POST http://127.0.0.1:8765/live-operations/preview-run-cost \
  -H 'Content-Type: application/json' \
  -d '{"selectedRoutines":["System Health Review"],"mode":"live_pilot"}'
```

Run one tiny Alfonzo live test:

```bash
curl -s -X POST http://127.0.0.1:8765/live-operations/test-alfonzo-live
```

If no `OPENAI_API_KEY` or Keychain key is configured, the test returns a blocked status and does not call OpenAI.

To configure OpenAI with an environment variable:

```bash
export OPENAI_API_KEY="..."
PYTHONPATH=/private/tmp/mission-control-backend-deps python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

The UI can also store the key in macOS Keychain through the local backend helper. The key must not be stored in SQLite, frontend localStorage, exports, logs, docs, or source files.

The local pricing records are editable safety estimates used for app-level budgeting. Treat OpenAI billing as the source of truth and keep OpenAI project-level budget alerts enabled.

GPU pods are optional later. They can be useful for sustained high-volume local/open-source inference, but they can cost more if idle and require deployment, networking, model serving, and monitoring. Use OpenAI efficiently first, then evaluate a GPU pod only after actual usage shows it would save money or improve reliability.

To store a key in macOS Keychain from the API:

```bash
curl -X POST http://127.0.0.1:8765/providers/openai/keychain \
  -H "Content-Type: application/json" \
  -d '{"apiKey":"sk-..."}'
```

## Mail / Admin Draft and Gmail Integration

v1.8 adds Gmail OAuth read/draft integration on top of the v1.2 draft-first Mail / Admin foundation. Gmail is not live by default. The backend works without Gmail credentials and continues to support sample/manual local draft workflows.

Endpoints:

- `GET /mail/provider-status`
- `POST /mail/provider/test`
- `GET /mail/messages`
- `POST /mail/messages/import-sample`
- `GET /mail/drafts`
- `POST /mail/drafts`
- `PATCH /mail/drafts/{draftId}`
- `POST /mail/drafts/{draftId}/request-send-approval`
- `POST /mail/drafts/{draftId}/send-approved`
- `GET /mail/gmail/status`
- `GET /mail/gmail/auth-url`
- `GET /mail/gmail/oauth-callback`
- `POST /mail/gmail/disconnect`
- `POST /mail/gmail/test`
- `GET /mail/gmail/messages?limit=10`
- `GET /mail/gmail/messages/{messageId}`
- `POST /mail/gmail/create-draft`
- `POST /mail/gmail/drafts/{draftId}/request-send-approval`
- `POST /mail/gmail/drafts/{draftId}/send-approved`
- `GET /admin/tasks`
- `POST /admin/tasks`
- `PATCH /admin/tasks/{taskId}`
- `POST /workflows/mail-admin-review`

Gmail setup:

1. Enable Gmail API in Google Cloud.
2. Configure the OAuth consent screen for local testing.
3. Create an OAuth client with redirect URI `http://127.0.0.1:8765/mail/gmail/oauth-callback`.
4. Start the backend with:

```bash
export GOOGLE_CLIENT_ID="..."
export GOOGLE_CLIENT_SECRET="..."
export GOOGLE_REDIRECT_URI="http://127.0.0.1:8765/mail/gmail/oauth-callback"
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

Scopes:

- `https://www.googleapis.com/auth/gmail.readonly`: limited recent message reads.
- `https://www.googleapis.com/auth/gmail.compose`: Gmail draft creation.
- `https://www.googleapis.com/auth/gmail.send`: sending an already approved Gmail draft only.

Token storage:

- Gmail OAuth tokens are not stored in SQLite.
- Default token path: `backend/data/secrets/gmail_token.json`.
- The token path is gitignored and chmodded owner-only where possible.
- Optional override: `MISSION_CONTROL_GMAIL_TOKEN_PATH`.
- Disconnecting Gmail removes the local token file.
- Revoke access fully from the connected Google account security settings.

Current behavior:

- Provider status returns `not_configured` without Google credentials, `needs_auth` with credentials but no token, and `connected` after OAuth.
- Sample messages can be imported for local workflow testing.
- Local drafts can be created without Gmail.
- Local admin tasks can be created without Gmail.
- Mail/Admin Review can process sample/manual data or connected Gmail summaries.
- Gmail message reads are limited and store summaries/metadata, not raw mailbox history.
- Gmail draft creation works only after OAuth connection.
- Sending requires a Gmail provider draft id and an approved approval gate.
- Delete, archive, label, forward, and automatic send behavior are not implemented.

Secrets rule: do not store OAuth secrets, access tokens, refresh tokens, mailbox credentials, or API keys in SQLite or exports.

## E-Commerce Division Foundation

v1.3 adds the E-Commerce Division as a draft/research layer behind Alfonzo Command Center. Use Alfonzo for high-level goals such as “Research Etsy product ideas for Printify” or run the division-specific scan controls for testing.

Endpoints:

- `GET /ecommerce/ideas`
- `POST /ecommerce/ideas`
- `GET /ecommerce/ideas/{ideaId}`
- `PATCH /ecommerce/ideas/{ideaId}`
- `GET /ecommerce/niches`
- `POST /ecommerce/niches`
- `POST /ecommerce/generate-ideas`
- `POST /ecommerce/validate-niche`
- `POST /ecommerce/ideas/{ideaId}/create-concept`
- `POST /ecommerce/ideas/{ideaId}/draft-listing`
- `POST /ecommerce/ideas/{ideaId}/pricing-analysis`
- `POST /ecommerce/ideas/{ideaId}/ip-risk-review`
- `GET /ecommerce/listing-drafts`
- `GET /ecommerce/product-concepts`
- `GET /ecommerce/pricing-analyses`
- `GET /ecommerce/ip-risk-reviews`
- `POST /ecommerce/feedback`
- `GET /ecommerce/feedback`
- `POST /workflows/ecommerce-opportunity-scan`

Current behavior:

- Product ideas, concepts, listing drafts, pricing analyses, SEO tags, and IP/trademark risk reviews are local draft records.
- Etsy, Shopify, Printify, suppliers, payment, ads, orders, samples, and live publishing are not connected.
- IP/trademark review is heuristic only and is not legal advice.
- Any publishing, product creation, paid API use, supplier contact, ad spend, purchase, or store change must create an approval gate before a future integration can act.
- E-Commerce records persist in SQLite after backend restart.

## Agent Workspaces + Workflow Engine

v1.7 adds the first reusable end-to-end workflow layer.

Endpoints:

- `GET /agent-workspaces`
- `GET /agent-workspaces/{agentName}`
- `GET /agent-workspaces/{agentName}/events`
- `GET /agent-workspace-events`
- `GET /agent-artifacts`
- `GET /agent-artifacts/{artifactId}`
- `PATCH /agent-artifacts/{artifactId}`
- `POST /agent-artifacts/{artifactId}/review`
- `POST /agent-artifacts/{artifactId}/approve`
- `POST /agent-artifacts/{artifactId}/reject`
- `GET /workflow-templates`
- `GET /workflow-templates/{templateId}`
- `POST /workflow-templates/{templateId}/start`
- `GET /workflow-runs`
- `GET /workflow-runs/{workflowRunId}`

Initial template:

- `local-business-service-pipeline`

The Local Business Service Pipeline creates local artifacts only: research summary, lead list, digital presence review, offer strategy, service asset package, QA report, risk review, outreach draft, Alfonzo review, and learning summary. It creates an approval gate before any outreach/contact action. It does not send email, contact businesses, publish websites, buy domains, deploy production systems, spend money, or use paid APIs.

Agent workspaces are durable SQLite-backed records. They show current agent status, recent events, artifacts produced, approvals requested, XP/level, and reliability/usefulness scores. These are operational visibility records, not claims of consciousness.

## Spatial Command Floor UI

v1.9 adds a frontend Command Floor as the default landing view. It does not add new backend autonomy. It visualizes existing records from:

- `/alfonzo/status`
- `/agent-workspaces`
- `/agent-workspace-events`
- `/agent-artifacts`
- `/workflow-runs`
- `/approval-gates` and `/approvals/pending`
- `/tools`, `/tools/executions`, `/tools/access-decisions`
- `/model-router/decisions`
- `/live-operations/source-readiness`
- system, database, execution, provider, and cost endpoints

The Command Floor shows rooms/zones, agent avatars, workflow board, system overview, approval gate widget, and terminal/event log. Empty/idle states are expected when no work has run yet.

v1.9A refines the frontend visual layer and adds Agent Communications Center. The communications center is currently derived from existing records: workspace events, workflow runs, artifacts, approval gates, and tool executions. Local user messages can be shown in the UI, and Alfonzo-directed messages can use the existing Command Center submission flow. There is no Slack, email-send, social, marketplace, or external messaging integration in this layer.

Approval cards shown in communications use the same approval endpoints as the Approval Console. Communications do not grant permission to bypass guardrails.

v1.9B adds `CommandFloorV2` as the default frontend floor. It is still a frontend-only cockpit over existing backend records. The classic Command Floor remains available as a fallback toggle. V2 uses an IDE explorer layout, CSS-only isometric room, real workspace-driven agent avatars, right system overview rail, and bottom terminal with Agent Comms.

Design notes live in `docs/design/COMMAND_FLOOR_V2.md`.

## QA and Repair Checklist

Before handing off runtime repair work:

```bash
python3 -m py_compile backend/app/*.py
python3 backend/scripts/smoke_test.py
npm run build
npm run tauri dev
```

Manual checks:

- Command Center classifies system, Florida, Mail/Admin, and E-Commerce requests.
- Run Mode starts, creates a cycle, runs safe enabled routines, and returns to idle/stopped or pauses for approval.
- Execution settings changes are reflected by `/alfonzo/status`.
- Tool Access Center shows blocked live email/store/social/trading tools honestly.
- System Data export, backup, and integrity check still work.
- Florida, Mail/Admin, E-Commerce, Learning, Execution Control, and Tool Access panels still load without crashing.

## Slack Agent Command Center + Kanban

v2.0 adds a Slack provider foundation and internal Kanban board.

Environment variables:

- `SLACK_BOT_TOKEN`: required for Slack API calls.
- `SLACK_APP_TOKEN`: optional, for future Socket Mode.
- `SLACK_SIGNING_SECRET`: optional, for future signed event handling.
- `SLACK_SOCKET_MODE_ENABLED`: set `true` only when Socket Mode credentials are present.
- `SLACK_DEFAULT_WORKSPACE_NAME`: optional display label.

Slack tokens are never stored in SQLite, never exported, and never shown in the frontend. Without Slack credentials, `/slack/status` returns `not_configured` and the app remains usable.

Endpoints:

- `GET /slack/status`
- `POST /slack/test`
- `GET /slack/channels`
- `GET /slack/channel-mappings`
- `POST /slack/channel-mappings`
- `PATCH /slack/channel-mappings/{mappingId}`
- `POST /slack/post-test-message`
- `POST /slack/sync-agent-event`
- `POST /slack/sync-approval`
- `GET /slack/messages`
- `GET /slack/commands`
- `GET /slack/socket/status`
- `POST /slack/socket/start`
- `POST /slack/socket/stop`
- `GET /kanban/boards`
- `POST /kanban/boards`
- `GET /kanban/boards/{boardId}/cards`
- `POST /kanban/boards/{boardId}/cards`
- `PATCH /kanban/cards/{cardId}`
- `POST /kanban/cards/{cardId}/sync-to-slack`

Channel mappings use existing Slack channel IDs/names. Mission Control does not auto-create channels, invite users, delete messages, or modify workspace settings.

Socket Mode is a safe foundation in this milestone: status/start/stop endpoints report configuration state, but the live listener is not activated by default. This avoids reconnect loops and unsafe command execution while the Slack command path is hardened.

Kanban cards are local SQLite records by default. Syncing a card to Slack requires a configured Slack provider and an enabled `kanban` channel mapping. Approval cards can mirror to Slack, but approving the underlying action still uses Mission Control approval gates.

## v2.1 Production Readiness

v2.1 hardens Slack/Kanban setup and adds production-readiness observability.

New endpoints:

- `GET /operations/live-summary`
- `GET /system/production-readiness`

Slack status now distinguishes `not_configured`, `configured`, `connected`, `auth_error`, `missing_scope`, `disabled`, and `error`. Slack channel mappings validate required channel fields and reject duplicate purpose/channel pairs. Agent event mirroring is importance-filtered to avoid Slack spam, and approval/Kanban sync paths block cleanly when Slack is not configured.

Local production references:

- `docs/dev/CODEBASE_RISK_AUDIT_V2_1.md`
- `docs/deployment/LOCAL_PRODUCTION_READINESS.md`
- `docs/deployment/SUPABASE_WORKER_READINESS.md`
