# Local Production Readiness

Mission Control can be run as a local production-style operating system, but it is not ready to expose publicly.

## Launch

1. Start backend on port `8765`.
2. Start the Tauri/frontend app.
3. Run `python3 backend/scripts/smoke_test.py`.
4. Check System -> Production Readiness.
5. Review pending approvals before any external action.

## Environment Variables

Use environment variables or approved local secure storage. Do not commit secrets.

- `OPENAI_API_KEY`
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_REDIRECT_URI`
- `SLACK_BOT_TOKEN`
- `SLACK_APP_TOKEN`
- `SLACK_SIGNING_SECRET`
- `SLACK_SOCKET_MODE_ENABLED`
- `SLACK_DEFAULT_WORKSPACE_NAME`

## Secrets Handling

Secrets must not be stored in SQLite or displayed in the frontend. OAuth tokens and Slack/OpenAI keys remain outside persisted app records.

## SQLite Safety

- Back up before migrations.
- Use System Data export/backup before deployment experiments.
- Do not commit runtime database files.

## OpenAI Cost Controls

Use Live Pilot mode, low per-run budgets, daily/monthly caps, and cloud-call limits. OpenAI project budgets are monitoring thresholds; app-level cost governance is the local control layer.

## Gmail

Gmail supports read/draft behavior only. Sending remains approval-gated. Do not expose OAuth tokens or raw email bodies publicly.

## Slack

Slack mirroring is disabled until tokens and explicit channel mappings are configured. No channel is auto-created in v2.1.

## Not Safe To Expose Publicly Yet

- Local backend without auth.
- Local SQLite database.
- OAuth redirect endpoints.
- Provider setup/status endpoints.
- Approval action endpoints.

## Recommended Hosting Path

Harden local workflows first, then add a worker process, then evaluate Supabase/cloud Postgres and auth.
