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
