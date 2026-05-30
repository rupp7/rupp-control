# Mission Control Backend

Local FastAPI backend foundation for Mission Control.

This server is intentionally local-only right now. It does not call paid APIs, scrape websites, send emails, execute trades, post listings, or publish content.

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

## Endpoints

- `GET /health`
- `GET /agents`
- `POST /boss-agent/assess`
- `GET /missions`
- `POST /missions`
- `GET /leads`
- `POST /leads`
- `POST /workflows/local-business-scan`

## Persistence

The backend uses SQLite at `backend/mission_control_backend.sqlite3`. The storage layer is deliberately small so it can be replaced with a stronger local database layer later.

## Guardrails

- No emails/messages are sent.
- No trades are executed.
- No paid APIs are called.
- No Shopify, Etsy, Printify, social media, Google, or Yelp integrations are connected.
- Local business scan produces placeholder leads only when explicitly triggered.
