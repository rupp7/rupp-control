# Local Backend Architecture Plan

Mission Control keeps the desktop UI local-first and routes future external work through explicit service adapters.

## Layers

1. UI state: React owns current missions, approvals, logs, memory notes, and Operator assessments.
2. Persistence: browser localStorage keeps local state durable until a database is introduced.
3. Service adapters: `src/services/*` exposes health checks and future command methods for each integration.
4. Local agent backend: a future localhost process should broker long-running agent jobs, credentials, tool execution, queues, and audit events.
5. External systems: Codex CLI, Ollama, OpenClaw, n8n, news/RSS, commerce APIs, and finance data should only be called through adapters.

## Rules

- The UI should never call external APIs directly.
- Every adapter starts with `getHealth()` and expands with typed command methods.
- Irreversible actions stay approval-gated before execution.
- Service health must distinguish `connected`, `disconnected`, and `not_configured`.
- Credentials belong in the local backend or OS keychain, not React state.
