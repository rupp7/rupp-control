from __future__ import annotations

import os

from .models import MailProviderStatus
from .storage import SQLiteStore
from .utils import now_iso


def get_mail_provider_status(store: SQLiteStore) -> MailProviderStatus:
    configured_email = os.environ.get("MISSION_CONTROL_GMAIL_ACCOUNT")
    existing = store.get_mail_provider_status()
    status = "not_configured"
    notes = "Gmail OAuth is not implemented yet. Sample/manual local draft workflows are available."
    if configured_email:
        status = "configured"
        notes = "A Gmail account hint is present, but OAuth/token handling is not implemented in this milestone."
    provider_status = MailProviderStatus(
        id="default",
        provider="gmail",
        status=status,
        connectedEmail=configured_email,
        scopes=["gmail.readonly", "gmail.compose"] if configured_email else [],
        lastCheckedAt=now_iso(),
        notes=notes,
    )
    if existing and existing.status == "disabled":
        provider_status = provider_status.model_copy(update={"status": "disabled", "notes": "Mail provider disabled by local settings."})
    return store.save_mail_provider_status(provider_status)


def test_mail_provider(store: SQLiteStore) -> MailProviderStatus:
    status = get_mail_provider_status(store)
    if status.status == "not_configured":
        return status.model_copy(update={"error": "Gmail OAuth is not configured. No mailbox was read."})
    return status.model_copy(update={"status": "configured", "notes": "Configuration detected, but live Gmail test is not implemented yet."})
