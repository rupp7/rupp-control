# Roadmap

## Phase 1: Desktop UI Foundation

- Build full-screen Tauri + React Mission Control dashboard.
- Add Alfonzo console, agent registry, mission queue, approvals, logs, memory, system status, guardrails, and integration panels.
- Use local state and seed agents.

## Phase 2: Persistence and Service Stubs

- Persist missions, logs, memory notes, Alfonzo assessments, and business leads with `localStorage`.
- Add service health stubs for Codex, Ollama, OpenClaw, n8n, News, E-Commerce, Finance, and Local Agent Backend.
- Wire service status into the System Status panel.

## Phase 3: Alfonzo Doctrine and Local Decision Engine

- Formalize Alfonzo behavior, schema, risk scoring, approval rules, and delegation policy.
- Improve local command assessment without external APIs.
- Add tests for assessment outputs, mission creation, and local business lead workflows.

## Phase 4: Local Backend Agent Server

- Add a local FastAPI backend process for job queues, tool execution, credentials, local database storage, audit events, and approval enforcement.
- Use SQLite for initial backend persistence.
- Expose health, agents, Boss Agent assessment, missions, leads, and placeholder workflow endpoints.
- Move execution capabilities out of React.
- Add health checks and connection management.

## Phase 5: News / Intel Agent

- Add configurable RSS/news sources.
- Generate local briefs, source summaries, alerts, and follow-up missions.
- Keep summaries informational unless user approves downstream actions.

## Phase 6: Builder Agent Using Codex

- Connect Codex CLI through the local backend.
- Allow supervised coding missions with diffs, checks, and logs.
- Require approval before destructive file operations.

## Phase 7: E-Commerce Draft Workflow

- Add draft listing creation for Shopify, Etsy, and Printify.
- Support product data, tags, pricing drafts, image requirements, and policy checks.
- Require approval before publishing or posting listings.

## Phase 8: Local Business Opportunity Scanner

- Add Local Business Scout, Web Audit Agent, Social Media Audit Agent, Offer Strategy Agent, Outreach Agent, Mail Agent, and Market Trends Agent workflows.
- Support local lead records, opportunity scoring, weakness summaries, service offers, and outreach drafts.
- Add Market Trends Agent research foundation with RSS/fallback source abstraction, trend classification, opportunity scoring, and mission suggestions.
- Add Local Business Scout research tasks with placeholder/manual/live-researched source labels.
- Keep all email/message sending approval-gated.
- Do not connect scraping, Google, Yelp, email, or paid APIs until explicitly implemented.

## Phase 9: Florida Business Intelligence Engine

- Target Jacksonville, Tallahassee, Orlando, and Tampa.
- Add Florida Local Business Scout, Digital Presence Detective, Website Audit Agent, No-Website Opportunity Agent, Social Media Audit Agent data support, Offer Strategy Agent, Outreach Draft Agent, Learning Memory Engine, and Opportunity Scoring Engine.
- Store richer lead, audit, market profile, learning memory, agent performance, and outcome records.
- Add city/filter controls, Website Audit panel, Learning Memory panel, and Boss Agent Review panel.
- Keep all data research-only, draft-only, and approval-gated before contact.

## v0.4 - Autonomous Mission Orchestrator

- Let Alfonzo - Boss Agent accept high-level goals and create ordered mission plans.
- Store mission plans, mission steps, orchestrator runs, approval gates, and agent tasks.
- Automatically run safe research, scoring, drafting, ranking, learning, and logging steps.
- Pause at approval gates before outreach, paid, destructive, publishing, finance, or production actions.
- Add the Autonomous Operations frontend panel.

## v0.5 - Agent Runtime + Model Router + Divisions

- Add multi-division structure: Local Business, E-Commerce, Content Creation, Market Intelligence, Builder / Coding, Finance Watcher, Automation, and Memory / Learning.
- Add Agent Runtime Profiles for each major agent.
- Add Model Provider stubs for OpenAI/cloud, Ollama, Codex CLI, n8n, OpenClaw, and deterministic local fallback.
- Add Model Router route decisions with reasons and fallback behavior.
- Show divisions, runtime profiles, providers, and route decisions in the frontend.
- Keep all providers as stubs; no paid model calls yet.

## v0.6 - Feedback + Learning Loop

- Add structured feedback for mission plans, mission steps, leads, Boss Agent recommendations, and model route decisions.
- Generate concrete LearningInsight records from feedback, lead outcomes, mission results, agent performance, route performance, scoring patterns, and Boss Agent review.
- Recalculate explainable ScoringAdjustment records and apply them to opportunity scoring.
- Recalculate AgentPerformanceSummary records for sub-agent quality review.
- Let Alfonzo, the orchestrator, Model Router, and scoring engine use feedback without making paid/cloud model calls.
- Add the frontend Learning Center with insight, scoring, performance, route feedback, and recent feedback surfaces.

## v0.7 - Real Agent Execution Layer

- Add a real Agent Execution Service behind the runtime layer.
- Add Ollama health, model listing, and local generation endpoints.
- Route Alfonzo and selected reasoning agents through Ollama when local models are available.
- Preserve deterministic fallback and label every execution as `real_model`, `deterministic_fallback`, `placeholder`, or `failed`.
- Store `AgentExecutionResult` records and show execution transparency in the UI.
- Keep all paid/cloud providers disabled and all external actions approval-gated.

## v0.8 - Execution Intelligence + Provider Controls

- Add `ExecutionSettings` with economy, balanced, high_intelligence, local_only, fallback_only, and custom modes.
- Add `ExecutionStatus` and optimization recommendations so the user can see Ollama health, real-model/fallback counts, timeouts, failures, average duration, warnings, and recommended mode.
- Add model benchmarking endpoints for Ollama and show benchmark results in the frontend.
- Route agents using execution mode, provider health, model availability, timeout settings, role toggles, route feedback, and local hardware fit.
- Keep balanced mode optimized for a 16GB MacBook: Alfonzo and Critic may use Ollama; high-volume operational steps stay deterministic by default.
- Preserve deterministic fallback and never silently escalate to paid/cloud providers.

## v0.9 - SQLite Persistence + Migration Hardening
- Replace ad hoc persistence setup with explicit SQLite initialization and versioned migrations.
- Default to `backend/data/mission_control.db` with `MISSION_CONTROL_DB_PATH` override support.
- Seed required defaults without duplication across restarts.
- Persist operational memory for missions, plans, steps, leads, executions, route decisions, feedback, learning insights, scoring adjustments, performance summaries, benchmarks, and settings.
- Add system export, backup, integrity-check, and guarded reset tooling.
- Surface schema version, record counts, database size, and integrity state in the frontend.

## v1.0 - Unified Command Center + Tool Access Framework
- Make Alfonzo Command Center the primary starting point.
- Group the app into Command Center, Operations, Divisions, Tools & Access, Learning, and System.
- Add command classification for division, intent, workflow, agents, tools, risk, approvals, blockers, and next action.
- Add ToolDefinition, ToolPermission, ToolExecutionRecord, and ToolAccessDecision records.
- Add tool registry endpoints and a Tool Access Center UI.
- Update orchestrator steps to carry required tools, access state, blocked reasons, approval gates, and tool execution ids.
- Keep email, store publishing, social posting, trades, spending, paid APIs, destructive actions, and external-facing automation blocked or approval-gated.

## v1.1 - Autonomous Run Mode + Provider Upgrade
- Add global autonomous run state, run cycles, and routine management.
- Let Alfonzo run safe routines from the Command Center: system health review, tool access review, learning insight review, market trend scan, Florida opportunity scan, pending approval review, and database backup reminder.
- Keep Codebase Improvement, Email Draft, E-Commerce, and Content routines disabled by default until those divisions are ready.
- Add OpenAI Cloud Provider settings and status support using `OPENAI_API_KEY`, with cloud calls disabled unless explicitly configured and enabled.
- Update Model Router so Alfonzo executive tasks can prefer a higher-capability configured cloud model, while sub-agents stay local/deterministic unless explicitly allowed.
- Preserve deterministic fallback, local Ollama support, and all approval gates.

## v1.2 - Mail/Admin Draft Integration

- Add mail draft/admin task workflows. No sending without approval.
- Add Mail / Admin division, mail triage agents, inbox summaries, local email drafts, admin tasks, and sample/manual review workflow.
- Add provider-status endpoints for Gmail preparation without storing OAuth secrets in SQLite.
- Keep Gmail live read/send disabled until OAuth and approval-safe sending are implemented.
- Add disabled-by-default Mail/Admin Review routine for Run Mode.

## v1.3 - E-Commerce Division Foundation

- Add E-Commerce as a first-class division behind Alfonzo Command Center.
- Support draft/research workflows for Etsy, Printify, Shopify, dropshipping, product ideas, POD, merch, digital products, and niche validation.
- Add E-Commerce agents for trend scouting, niche validation, dropshipping research, Printify concepts, Etsy drafts, Shopify planning, pricing, SEO tags, IP/trademark heuristics, and critique.
- Persist product ideas, niches, product concepts, listing drafts, pricing analyses, IP-risk reviews, workflow runs, and feedback in SQLite.
- Keep Etsy, Shopify, Printify, suppliers, ads, payments, orders, samples, publishing, and paid APIs not configured or approval-gated.

## v1.4A - System QA, Repair, Runtime Sync, and Optimization

- Stabilize Run Mode so cycles start, run safe routines, create clear summaries, stop cleanly, and do not remain permanently stuck as `running`.
- Make Alfonzo runtime status a single source of truth across Command Center, Run Mode, Execution Control, Runtime, and mission-step views.
- Keep execution settings, provider/model selection, fallback mode, OpenAI/Ollama availability, route decisions, and UI status in sync after settings changes.
- Harden Tool Access checks before routines and orchestrator steps run.
- Add smoke-test tooling and a standard startup/testing checklist.
- Improve user-facing error messages, backend reconnect behavior, and diagnostics without adding new autonomous external capabilities.

## v1.5 - OpenAI Primary Execution + Cost Governance + Real Data Mode

- Completed.
- Make OpenAI the primary provider for Alfonzo executive planning and high-value reasoning when `OPENAI_API_KEY` exists, the provider is enabled, role config permits it, and cost governance allows it.
- Keep Ollama/local secondary routes and deterministic fallback for offline, smoke-test, provider failure, and emergency continuity.
- Add role-based model mapping for Alfonzo, Critic/Risk, research, drafting, summarization, classification, E-Commerce ideation, mail drafting, code review planning, and fallback.
- Add app-level cost governance, usage ledger, cost decisions, local pricing config, and budget warnings/blocks.
- Add Real Data Mode so placeholder/sample workflows are labeled and can be restricted or blocked.
- Add Model & Cost Control UI under Tools & Access.

## v1.6 - Live Operations Setup: OpenAI Activation + Real Source Readiness + Approval Console

- Completed.
- Add Live Operations mode with `development`, `guided_live`, `live_safe`, and `paused` states.
- Add OpenAI Activation Wizard so Alfonzo can be moved from local/fallback mode to OpenAI-backed guided live operation.
- Add optional macOS Keychain storage for the OpenAI key. API keys must not be stored in SQLite or shown back to the frontend.
- Add Real Source Readiness dashboard for Local Business, Mail/Admin, E-Commerce, Content Creation, Builder/Coding, and Market Intelligence.
- Add centralized Approval Console for pending and historical approval gates.
- Add logs-first activity summary so the user can monitor completed agent work, cost, warnings, placeholder use, and approvals.
- Keep email sending, store publishing, social posting, trades, purchases, paid APIs, and destructive actions blocked or approval-gated.

## v1.6A - Cost-Optimized OpenAI Live Pilot

- Completed.
- Add `live_pilot` mode so Alfonzo can use OpenAI for executive tasks while sub-agents stay deterministic/local unless explicitly allowlisted.
- Default low-cost budgets: daily `$1.00`, monthly `$20.00`, per-run `$0.05`, per-cycle `$0.15`, warning at 50%, hard stop at 90%.
- Cap cloud calls at 3 per run and 5 per cycle.
- Add cost preview before Run and a one-call Alfonzo live test endpoint.
- Compress OpenAI prompts, cap output, and prefer structured concise responses.
- Keep fallback for emergency/offline/smoke tests, not as the normal path when OpenAI is configured.
- Document GPU pods as optional later after real usage patterns justify sustained local/open-source inference capacity.

## v1.7 - Agent Workspaces + End-to-End Workflow Engine

- Completed.
- Add Agent Hubs so each agent has a visible workspace, status, events, artifacts, XP/level, reliability/usefulness scores, and approval history.
- Add reusable workflow templates and workflow runs.
- Add the Local Business Service Pipeline: lead selection, digital presence review, offer strategy, local service asset drafts, QA/test report, risk review, outreach draft, Alfonzo review, approval gate, and learning note.
- Add Service Asset Builder Agent and QA/Test Agent.
- Add artifact review flow: draft -> reviewed -> approved/rejected -> archived.
- Keep all contact, email sending, publishing, domain purchase, production deploy, paid tools, and destructive actions approval-gated or disabled.

## v1.8 - Real Gmail OAuth + Draft/Read Integration

- Completed.
- Add safe Gmail OAuth with `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and local redirect URI.
- Store Gmail OAuth tokens outside SQLite in a gitignored local token file. Do not expose tokens in the UI or logs.
- Add limited recent Gmail reads, sanitized message detail previews, local/admin task generation, and Gmail draft creation.
- Add Mail/Admin Review Pipeline artifacts for inbox summary, tasks, drafts, QA, risk review, Alfonzo review, and learning summary.
- Keep email sending approval-gated. No delete, archive, label, forward, or automatic send behavior.

## v1.9 - Spatial Agent Command Floor UI

- Completed.
- Add Command Floor as the default landing view.
- Add left explorer navigation, top command bar, right system overview rail, bottom terminal/event log, and visual approval gate.
- Show agents as worker nodes grouped into operational rooms: Alfonzo Command, Local Business Lab, Mail/Admin Desk, E-Commerce Studio, Tool Vault, Learning Core, Builder/Code Bay, Approval Gate, and System/Data Core.
- Show workflow runs in a lightweight board grouped by status.
- Add agent detail drawer using real workspace events, artifacts, route decisions, tools, and approvals.
- Preserve all existing panels under Command Center, Operations, Agent Hubs, Divisions, Tools & Access, Live Ops, Learning, and System.

## v1.9A - Command Floor Visual Refinement + Agent Communications Center

- Completed.
- Refine Command Floor into a brighter spatial operations room with CSS-only workstation zones, floor grid, soft shadows, status lights, and worker avatars.
- Add Agent Communications Center as an internal operations stream derived from workspace events, workflow runs, artifacts, tool executions, and approval gates.
- Allow user messages to Alfonzo or individual agents from the floor. Messages do not bypass Tool Access or approval gates.
- Show approval requests as communication cards with approve/reject controls that call the existing Approval Console behavior.
- Keep the communications layer internal. There is no Slack, email, social, publishing, or external action integration in this milestone.

## v1.9B - Sims IDE Explorer Command Floor Redesign

- Completed.
- Add `CommandFloorV2` as the default Command Floor while preserving the classic Command Floor as a fallback toggle.
- Build a bright IDE-style layout with icon rail, Mission Control explorer tree, centered command/search pill, central CSS isometric room, right system overview rail, and bottom terminal panel.
- Render station-like room objects for Alfonzo Command, Local Business Lab, Mail/Admin Desk, E-Commerce Studio, Tool Vault, Learning Core, Builder/Code Bay, Approval Gate, and System/Data Core.
- Render CSS-only agent workers from real `AgentWorkspace` data with muted/offline states when a matching workspace is absent.
- Integrate Agent Communications into the bottom panel as an `Agent Comms` tab.
- Keep all existing Command Center, Operations, Agent Hubs, Divisions, Tools & Access, Live Ops, Learning, System, Mail/Admin, E-Commerce, Florida, and Approval Console routes available.

## v2.0 - Slack Agent Command Center + Kanban Integration

- Current milestone.
- Add Slack provider status, env-only token detection, auth test, channel listing, channel mappings, message records, and command records.
- Add safe Socket Mode foundation status/start/stop endpoints without enabling an always-on listener by default.
- Add Slack Tool Access entries: read, post, approval, Kanban, and disabled delete/admin.
- Add internal Kanban boards/cards for workflow, artifact, approval, and agent-task coordination.
- Add Slack Integration + Kanban UI under Tools & Access.
- Keep Slack channel creation, workspace admin, message deletion, external outreach, email sending, publishing, spending, and unsafe commands blocked or approval-gated.

## v2.1 - Slack Live QA + Agent Communications Hardening

- Harden Slack interactive approvals, command ingestion, event throttling, and message update behavior.

## v2.2 - Scheduler / Recurring Autonomous Operations

- Add recurring autonomous scans and review queues.

## v2.3 - Codex Builder Agent Integration

- Add supervised Codex Builder Agent integration with reviewable diffs and approval before file changes.

## v2.4 - E-Commerce Real Draft Integrations

- Connect draft/sandbox Etsy, Printify, and Shopify preparation flows without publishing live listings.

## v2.5 - Content Creation Division

- Add content planning, drafting, review, and approval-gated publishing preparation.

## v2.6 - Advanced Production Deployment + Hosting

- Prepare local/hosted production deployment patterns and observability.

## v2.7 - Open at Login / Autostart

- Add supervised startup behavior for the desktop app and backend.

## v2.8 - Supervised Self-Improving Codebase

- Allow codebase improvement planning and reviewed implementation loops with strict approval before edits.

- Add sandbox/draft-only Etsy, Shopify, and Printify provider readiness where safe.

## v2.4 - Content Creation Division

- Add content strategy, draft workflows, repurposing, and publishing approval gates.

## v2.5 - Advanced Gamification + Welcome Screen

- Add individual agent hubs, progression, agent unlock/progression, and command center state.

## v2.6 - Open at Login / Autostart

- Add optional user-controlled Tauri autostart/open-at-login support.

## v2.7 - Supervised Self-Improving Codebase

- Add supervised codebase self-improvement after runtime stability is solid.
## Current

### v2.1 - Production Readiness + Slack Live QA + Agent Operating Loop Hardening

- Harden Slack status, channel mapping, blocked sync paths, approval mirroring, and agent event mirroring.
- Harden internal Kanban as an operational task layer.
- Add `/operations/live-summary` for operator observability.
- Add `/system/production-readiness` for local production/setup blockers.
- Document Supabase/worker readiness without migrating yet.

## Future

- v2.2 - Supabase Cloud Data/Auth/Queue Readiness Implementation
- v2.3 - Worker Process / Background Jobs
- v2.4 - Scheduler / Recurring Autonomous Operations
- v2.5 - Codex Builder Agent with GitNexus
- v2.6 - E-Commerce Real Draft Integrations
- v2.7 - Content/YouTube Pipeline, Policy-Compliant
- v2.8 - Voice Control Commands
- v2.9 - Advanced Production Deployment + Hosting
- v3.0 - Supervised Self-Improving Codebase
