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

## Phase 10: OpenClaw Remote Control

- Add remote/browser/computer control through explicit task sessions.
- Keep sensitive actions approval-gated.
- Log actions and outcomes.

## Phase 11: n8n Workflow Automation

- Add workflow drafting, local preview, and supervised deployment.
- Require approval before enabling workflows with external side effects.

## Phase 12: Finance Watcher

- Add market watchlists, alerting, portfolio context, and risk briefs.
- Keep trading execution disabled by default.
- Require explicit approval before any order placement.

## Phase 13: Optional Supervised Execution

- Add tightly scoped supervised execution for approved high-risk workflows.
- Require action-specific approvals, audit logs, rollback plans, and clear stop conditions.

## Later: Command Center Expansion

- Add a "Welcome {{User}}" sci-fi intro screen.
- Add gamified command center progression.
- Add individual agent hubs.
- Add an agent unlock/progression system.
- Add Tauri autostart/open-at-login support using the official Tauri autostart plugin.
- Make autostart optional and user-controlled from settings.
- Do not enable autostart by default.
- Add real Gmail/mail draft integration with send approval gates.
- Add real Google Business/search provider integration.
- Add a real website crawler with rate limits, domain limits, and audit logs.
- Add social media public audit integration that avoids private or login-required content.
- Add n8n workflow automation.
- Add OpenClaw remote control.
