from datetime import datetime, timezone
from uuid import uuid4

from .models import ActivityLogEntry


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id() -> str:
    return str(uuid4())


def make_log(message: str, tone: str = "info") -> ActivityLogEntry:
    return ActivityLogEntry(id=new_id(), timestamp=now_iso(), message=message, tone=tone)
