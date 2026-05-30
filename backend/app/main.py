from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agents import get_agent_registry
from .boss_agent import assess_command
from .models import BossAgentAssessRequest, BusinessLead, BusinessLeadCreate, Mission, MissionCreate
from .storage import SQLiteStore
from .workflows import run_local_business_scan

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR.parent / "mission_control_backend.sqlite3"

store = SQLiteStore(DB_PATH)

app = FastAPI(title="Mission Control Local Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420", "http://127.0.0.1:1420", "tauri://localhost"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "mode": "local",
        "database": str(DB_PATH),
        "externalApisEnabled": False,
        "emailSendingEnabled": False,
        "tradingEnabled": False,
        "commercePostingEnabled": False,
    }


@app.get("/agents")
def agents():
    return get_agent_registry()


@app.post("/boss-agent/assess")
def boss_agent_assess(payload: BossAgentAssessRequest):
    return assess_command(payload.userCommand)


@app.get("/missions", response_model=list[Mission])
def list_missions():
    return store.list_missions()


@app.post("/missions", response_model=Mission)
def create_mission(payload: MissionCreate):
    return store.create_mission(payload)


@app.get("/leads", response_model=list[BusinessLead])
def list_leads():
    return store.list_leads()


@app.post("/leads", response_model=BusinessLead)
def create_lead(payload: BusinessLeadCreate):
    return store.create_lead(payload)


@app.post("/workflows/local-business-scan")
def local_business_scan():
    return run_local_business_scan(store)
