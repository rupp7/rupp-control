# Mission Control Smoke Test

Use this checklist after backend/frontend repair work. The standard backend URL is `http://127.0.0.1:8765`.

## Start Backend

```bash
cd backend
PYTHONPATH=/private/tmp/mission-control-backend-deps python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

## Run Script

From the project root:

```bash
python3 backend/scripts/smoke_test.py
```

To target another backend URL:

```bash
MISSION_CONTROL_BACKEND_URL=http://127.0.0.1:8765 python3 backend/scripts/smoke_test.py
```

## Manual Curl Checks

```bash
curl -s http://127.0.0.1:8765/health
curl -s http://127.0.0.1:8765/system/database-status
curl -s http://127.0.0.1:8765/system/integrity-check
curl -s http://127.0.0.1:8765/execution-status
curl -s http://127.0.0.1:8765/alfonzo/status
curl -s http://127.0.0.1:8765/tools
curl -s http://127.0.0.1:8765/slack/status
curl -s http://127.0.0.1:8765/slack/socket/status
curl -s http://127.0.0.1:8765/slack/channel-mappings
curl -s http://127.0.0.1:8765/kanban/boards
curl -s http://127.0.0.1:8765/kanban/boards/mission-control-board/cards
curl -s -X POST http://127.0.0.1:8765/command-center/submit -H "Content-Type: application/json" -d '{"command":"Check system status."}'
curl -s -X POST http://127.0.0.1:8765/autonomous/run -H "Content-Type: application/json" -d '{"triggerType":"manual_run"}'
curl -s -X POST http://127.0.0.1:8765/autonomous/stop
curl -s http://127.0.0.1:8765/mail/provider-status
curl -s http://127.0.0.1:8765/mail/gmail/status
curl -s http://127.0.0.1:8765/mail/gmail/auth-url
curl -s -X POST http://127.0.0.1:8765/mail/gmail/test
curl -s http://127.0.0.1:8765/providers/ollama/health
```

The smoke test intentionally exercises safe workflows only. It does not send email, publish listings, post externally, trade, spend money, or delete data.

Without Gmail credentials, Gmail status should return `not_configured` and auth-url should return a setup blocker. That is a passing state for local development.

Without Slack credentials, Slack status should return `not_configured`, Socket Mode should report `not_configured`, and Kanban boards should still load locally. Slack posting/syncing should block cleanly until `SLACK_BOT_TOKEN` and channel mappings are configured.
## v2.1 Coverage

The smoke test now checks:

- Slack status and Socket Mode no-credentials paths.
- Slack messages/commands list endpoints.
- Kanban board/card create and update.
- Kanban sync-to-Slack blocked path when no mapping/provider is configured.
- `/operations/live-summary`.
- `/system/production-readiness`.

Run:

```bash
python3 backend/scripts/smoke_test.py
```

The script temporarily switches execution to `fallback_only` and placeholder/sample data where needed, then restores the prior settings.
