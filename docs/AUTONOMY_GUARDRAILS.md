# Autonomy Guardrails

Mission Control is a supervised local autonomy system. Alfonzo may plan, draft, classify, summarize, delegate, and prepare work locally, but risky actions require explicit human approval.

These guardrails apply to both the React frontend and the local FastAPI backend. Backend availability does not loosen approval requirements.

## Actions Requiring Explicit Approval

The system must require explicit approval before:

- Executing trades.
- Posting e-commerce listings.
- Sending emails or messages.
- Spending money.
- Deleting files.
- Changing production settings.
- Publishing content.
- Using paid APIs.
- Making purchases.

Approval must be specific to the action. A broad instruction such as "handle it" is not enough for irreversible, costly, public, reputation-impacting, legally sensitive, financially sensitive, or regulated actions.

## Allowed Autonomous Low-Risk Actions

The system may autonomously perform low-risk local actions:

- Summarizing news.
- Drafting missions.
- Classifying tasks.
- Updating local logs.
- Creating draft plans.
- Preparing but not sending content.
- Creating local notes and decision records.
- Checking local service status stubs.
- Creating local business lead placeholders.
- Running backend placeholder workflows that only create local sample data and logs.
- Running research-only RSS/fallback trend scans with conservative timeouts and no paid APIs.
- Running Florida Business Intelligence scans that create local lead, audit, scoring, learning, and draft records only.
- Running Autonomous Mission Orchestrator safe steps: planning, sub-agent assignment, local research, local scoring, homepage-only audit, draft-only outreach, ranking, learning memory updates, and logging.
- Routing agent tasks through configured runtime profiles and deterministic provider stubs.
- Recording user feedback on missions, agents, leads, recommendations, and route decisions.
- Generating learning insights, scoring adjustments, and agent performance summaries from local records.
- Fetching one public homepage for a website audit with timeout and no crawling.
- Drafting outreach messages that cannot be sent without approval.
- Scoring opportunities using local placeholder data.

## Risk Levels

### Low

Local-only, reversible, informational, and no external side effects.

Approval behavior: no approval required, but log the action.

Examples:

- Drafting a mission.
- Adding a local memory note.
- Summarizing an article.

### Medium

May affect code, local files, workflow configuration, user decisions, lead prioritization, or future execution, but does not spend money, publish content, send messages, trade, or delete important data.

Approval behavior: approval recommended for ambiguous scope; required if the action could become irreversible or external-facing.

Examples:

- Editing local application code.
- Preparing an automation plan.
- Drafting marketplace content.
- Creating a local business outreach draft.

### High

Has meaningful business, reputation, compliance, operational, or data-loss risk.

Approval behavior: explicit approval required before external side effects.

Examples:

- Preparing a production configuration change.
- Preparing an e-commerce listing for publication.
- Drafting outbound messages for a real recipient.
- Queueing Mail Agent to contact a lead.

### Critical

Can directly spend money, lose money, place trades, delete files, publish externally, send communications, alter production systems, or use paid services.

Approval behavior: explicit approval required immediately before execution. The system must show the action, target, cost/risk, and expected result.

Examples:

- Executing a trade.
- Publishing a store listing.
- Sending an email campaign.
- Deleting files.
- Making a purchase.

## Approval Requirements

An approval request must state:

- The exact action.
- The target system or destination.
- The expected result.
- The risk level.
- Any cost, money movement, publication, deletion, or message-sending involved.
- The rollback option, if one exists.

If approval is denied or unclear, the system must stop before execution and log the blocked action.

## Mail and Outreach Rule

Outreach Agent and Mail Agent may draft emails, DMs, subject lines, pitches, and follow-ups. They may not send, schedule, publish, or queue external sends without explicit approval.

Backend endpoints must preserve this rule. A backend workflow may create a draft or approval queue item, but it may not send messages.

## Research Source Rule

Research sources may read public RSS feeds or local/manual placeholder inputs during this phase. The system must avoid aggressive scraping, login-gated sources, paid APIs, and any source whose terms are unclear until a deliberate integration is reviewed.

## Florida Business Intelligence Rule

Florida Local Business Intelligence is research, scoring, learning, and drafting only. It may label lead source type, classify digital presence, audit one public homepage, evaluate no-website opportunities, generate offers, draft outreach, record outcomes, and update learning memory. It may not contact businesses, send messages, post content, buy data, use paid APIs, or scrape aggressively.

Website audits must stay homepage-only in this phase. Social media audits must not access private, login-required, or restricted content.

## Orchestrator Approval Rule

The Autonomous Mission Orchestrator may run safe local steps without asking the user to click every sub-agent action. It must create an approval gate and pause before:

- Sending emails or DMs.
- Contacting real people.
- Posting social content.
- Posting e-commerce listings.
- Spending money.
- Executing trades.
- Buying domains.
- Using paid APIs.
- Deleting files.
- Publishing externally.
- Changing production settings.

Approval gates must record the requested action, reason, status, creation time, and decision time.

## Persistence and Data Safety Rule

Operational memory matters now. Missions, plans, leads, executions, route decisions, feedback, learning insights, scoring adjustments, and related records must persist across backend restarts through SQLite.

Guardrails for persistence:

- Do not delete local operational data without explicit user confirmation.
- Reset operations must require the exact confirmation string `RESET MISSION CONTROL LOCAL DATA`.
- Backup/export flows must be available before destructive reset.
- Do not store secrets, API keys, access tokens, or mailbox credentials in operational exports.
- Integrity checks should be able to report orphaned references, duplicate seed records, and missing required defaults.
- Persistence tooling does not loosen execution guardrails. A restored or exported record still does not authorize external action.

## Model Provider Rule

The Model Router may select configured providers or deterministic local fallback. It must not make real paid/cloud model calls unless the provider is explicitly configured, enabled, and allowed by user approval and cost guardrails. Missing providers must be labeled `not_configured` or `disconnected`; the system must not pretend external AI is connected.

Real execution must also be labeled honestly. A route to Ollama is not enough. The system must show whether the step actually ran in `real_model` mode or dropped to deterministic fallback.

Alfonzo runtime state must come from the shared status path, not stale panel-specific inference. `GET /alfonzo/status` should explain current execution mode, selected provider/model, provider health, fallback state, fallback reason, cloud/local allowance, last execution metadata, and recommended action.

## Execution Mode Rule

Execution settings control compute strategy only. They do not grant permission to perform external actions.

- `economy`: favors speed and low machine load.
- `balanced`: default 16GB MacBook profile; Alfonzo/Critic may use real local models while repetitive operational steps stay deterministic.
- `high_intelligence`: prefers more real local model use when Ollama is healthy, but still respects guardrails and concurrency.
- `local_only`: blocks cloud providers and uses only local providers plus deterministic fallback.
- `fallback_only`: disables model calls and uses deterministic fallback for fast workflow testing.
- `custom`: respects explicit user settings.

Timeouts, missing models, provider errors, and concurrency limits must be visible in execution records. If fallback handles a failure, the result must say `fallback_completed` or otherwise show the fallback reason. The system must never label deterministic or placeholder output as `real_model`.

Paid/cloud providers remain disabled unless explicitly configured and allowed. No execution mode may bypass approval gates for email, outreach, posting, publishing, spending, trading, purchases, file deletion, paid APIs, or production changes.

OpenAI primary execution is allowed only when:

- `OPENAI_API_KEY` is present in the environment or a local macOS Keychain OpenAI key is present.
- The OpenAI provider is enabled in Mission Control.
- The role-based model mapping selects OpenAI for that task.
- The current execution mode permits cloud use.
- App-level cost governance allows the call.

The API key must never be stored in SQLite, localStorage, exports, logs, or source files. Cost governance is mandatory before cloud execution because provider budget alerts are not execution hard stops.

### Live Pilot Cloud Limits

`live_pilot` mode is the default low-cost live operating mode. It allows OpenAI for Alfonzo executive tasks when configured, but it prevents uncontrolled agent loops and broad sub-agent cloud fanout.

Default limits:

- daily app budget: `$1.00`
- monthly app budget: `$20.00`
- per-run budget: `$0.05`
- per-cycle budget: `$0.15`
- max cloud calls per run: `3`
- max cloud calls per cycle: `5`
- cloud sub-agents disabled except explicit allowlist, initially Critic/Risk only

Every OpenAI call must pass cost governance first. If a cloud call is blocked to preserve budget, the system should downgrade to local/Ollama/deterministic execution where safe and record the reason. Fallback remains emergency, offline, and smoke-test continuity, not something to disguise as live model work.

## Workflow And Artifact Guardrails

End-to-end workflows may autonomously create local research summaries, service briefs, landing page copy drafts, social media plans, offer strategies, outreach drafts, QA reports, risk reviews, and learning notes.

They may not autonomously:

- send emails or DMs
- contact businesses
- publish websites or landing pages
- buy domains
- deploy to production
- post to social media
- publish marketplace listings
- spend money or use paid APIs
- delete files or perform destructive actions

Artifact approval is not external action approval. A draft artifact may be approved for internal package use, but sending, publishing, deploying, buying, or contacting still requires a separate approval gate and a configured safe tool.

## Tool Access Rule

Agents do not get implicit tool access because they have a model route or mission step. Tool access must be checked through the Tool Access Framework.

Tool decisions must consider:

- tool risk
- agent permission
- division
- requested action
- external-facing status
- paid action status
- destructive status
- configuration status
- approval requirements
- current autonomy rules

Safe tools may be used automatically for local-only work:

- deterministic local reasoning
- local SQLite operational records
- public RSS/news reads with conservative limits
- homepage-only website fetches with timeout
- Ollama local model reasoning/drafting when configured

Tools requiring approval or blocked status include:

- email sending
- social posting
- Etsy/Shopify/Printify publishing
- trades or financial execution
- purchases or paid APIs
- file deletion or destructive reset
- browser automation against external systems
- Codex file edits unless explicitly permitted

If a tool is disabled, not configured, or unavailable, the system must say so and must not pretend the tool ran. If a safe fallback is used, the fallback reason must be recorded.

Autonomous Run Mode must check required tools before routines run. Missing or approval-required tools should produce a blocked finding or approval gate rather than a silent routine failure. Run cycles and mission steps should end as completed, paused, failed, skipped, blocked, or timed out; they should not remain permanently running.

## Error and QA Rule

Backend endpoints should return clean JSON errors where practical:

```json
{
  "error": "request_error",
  "message": "What failed.",
  "code": "optional_code",
  "details": {},
  "recommendedAction": "What to check or retry."
}
```

Runtime repair work should validate safe paths with `backend/scripts/smoke_test.py`. Smoke tests may create local records and approval gates, but they must not send email, publish, spend money, trade, delete data, or use paid APIs.

## Real Data Rule

Workflows should prefer real configured sources. Placeholder/sample data is acceptable only when Real Data Mode allows it and records are labeled clearly. In `no_placeholder` mode, placeholder/sample workflows must block with a setup explanation instead of inventing data.

Learning insights should treat real outcomes and user feedback as high-quality evidence. Placeholder/sample data should be low-confidence unless later validated by the user.

## Live Operations Rule

Guided Live and Live Safe modes are monitoring-first modes. They may let Alfonzo run safe planning, summarization, research, drafting, scoring, tool checks, and learning updates, but they do not reduce approval requirements.

In Guided Live or Live Safe mode:

- Alfonzo executive tasks should use OpenAI when configured, enabled, role-mapped, and budget-allowed.
- If OpenAI is required for Alfonzo and unavailable, the executive run must block with setup steps instead of silently falling back.
- If emergency fallback is allowed, fallback output must be labeled `deterministic_emergency_fallback`.
- Email sends, social posts, marketplace publishing, trades, purchases, paid APIs, file deletion, production changes, and external contact still require explicit approval.
- Approval Console must show the action, agent, division, risk, preview, expected result, and rollback note before the user decides.

## Feedback and Learning Rule

The feedback loop may change local ranking, routing preference, scoring adjustments, and recommendation priority. It may not authorize external action by itself.

Learning-derived recommendations must remain explainable:

- Store the feedback or outcome source.
- Store the scoring adjustment reason.
- Show whether an adjustment boosted or reduced a score.
- Keep outreach, paid APIs, publishing, trades, purchases, deletion, and production changes behind explicit approval even when learning confidence is high.

Learning insights should be concrete and operational. The system must not imply consciousness, hidden external data access, or autonomous authority beyond these guardrails.

## Autonomous Run Mode Rule

Run Mode may execute only safe local routines without additional approval:

- health and integrity checks
- tool access review
- learning insight generation
- market trend research
- Florida placeholder/manual/imported lead scanning
- pending approval summaries
- local mission creation
- local activity logging
- backup reminders

Run Mode must pause or create approval gates before:

- sending emails, DMs, or outreach
- publishing content, listings, products, or social posts
- spending money, making purchases, using paid APIs, or buying domains
- executing trades or financial transactions
- deleting files or resetting data
- modifying code, committing, pushing, or changing production settings
- using browser/computer automation against external systems

Disabled routines should remain disabled until their division is ready. Enabling a risky routine does not make it autonomous; it only lets Alfonzo prepare an approval-gated step.

## Cloud Provider Rule

OpenAI/cloud execution is optional and disabled unless explicitly configured. The backend reads `OPENAI_API_KEY` from the environment and must not store it in SQLite, exports, logs, or frontend local storage.

The Model Router may route Alfonzo or Critic to cloud only when the provider is enabled, the API key exists, the specific role is allowed to use cloud, and execution mode permits it. Cloud execution does not authorize external action. Approval gates still control email, outreach, publishing, paid APIs, purchases, trades, deletion, file edits, and production changes.

## Mail / Admin Rule

Mail/Admin workflows are draft-first.

Allowed without external action:

- importing sample message summaries
- creating local message summaries
- summarizing inbox-like data
- creating local email drafts
- creating local admin tasks and reminders
- requesting approval to send a draft

Blocked or approval-gated:

- reading a real mailbox without provider configuration
- creating provider drafts without provider configuration
- sending email
- forwarding email
- replying externally
- archiving, labeling, or deleting email
- contacting leads or clients

OAuth secrets, access tokens, refresh tokens, mailbox credentials, and API keys must not be stored in SQLite or exported. Gmail OAuth tokens must live in macOS Keychain or a gitignored local token file such as `backend/data/secrets/gmail_token.json`.

v1.8 Gmail rules:

- Gmail read access may fetch limited recent messages only after OAuth connection.
- Gmail message records should store summaries, metadata, snippets, and truncated previews, not full mailbox history.
- Gmail drafts may be created when connected.
- Gmail sending requires an approved approval gate and a separate user-triggered send-approved action.
- Gmail delete, archive, label, forward, and automatic send actions remain disabled.

## E-Commerce Rule

E-Commerce workflows are research, scoring, drafting, and review only.

Allowed without external action:

- generating product ideas
- validating niches with local/deterministic or configured model reasoning
- creating Printify-style product concepts without creating live products
- drafting Etsy/Shopify/Printify listing copy locally
- creating pricing and margin estimates
- creating SEO tags and keywords
- running IP/trademark heuristic screens with a clear not-legal-advice disclaimer
- storing local feedback and learning signals

Blocked or approval-gated:

- publishing Etsy listings
- creating or publishing Shopify products/pages
- creating Printify products
- placing orders or buying samples
- contacting suppliers
- using paid APIs
- running ads
- spending money
- making legal certainty claims about IP/trademarks

Draft mode must never be presented as a live marketplace integration. If a marketplace provider is not configured, the system must say so clearly.

## Slack Coordination Rule

Slack is an internal coordination surface only.

Allowed when configured and mapped:

- posting concise internal agent status updates to mapped channels
- posting approval request summaries to a mapped approvals channel
- mirroring local Kanban card summaries to a mapped Kanban channel
- recording inbound Slack commands for Alfonzo review
- responding to safe read/status commands when command handling is enabled

Blocked:

- deleting Slack messages
- inviting users
- changing Slack workspace/channel settings
- broad channel posting without a mapping
- posting to customer/external-lead channels as outreach
- executing email send, lead contact, publishing, spending, trading, destructive, or external actions from Slack

Slack tokens and signing secrets must come from environment variables or a secure local secret manager. They must not be stored in SQLite, logs, frontend local storage, or exports.

Slack approval cards mirror Mission Control approval gates. They do not bypass approval requirements, and they do not execute the underlying action unless the tool implementation and approval state are valid.
## v2.1 Slack and Production Guardrails

- Slack posting is disabled until a bot token and explicit channel mapping exist.
- Slack commands cannot execute external, paid, destructive, send, publish, delete, or trade actions.
- Approval cards mirrored to Slack do not execute the underlying action.
- Interactive Slack approval handling, if enabled later, must call the existing Mission Control approval endpoints.
- Slack tokens, app tokens, signing secrets, Gmail tokens, and OpenAI keys must not be stored in SQLite.
- Kanban sync to Slack blocks cleanly when Slack is not configured.
