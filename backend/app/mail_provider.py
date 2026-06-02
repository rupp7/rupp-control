from __future__ import annotations

from .gmail_provider import gmail_status, test_gmail_connection
from .models import MailProviderStatus
from .storage import SQLiteStore


def get_mail_provider_status(store: SQLiteStore) -> MailProviderStatus:
    existing = store.get_mail_provider_status()
    if existing and existing.status == "disabled":
        return existing
    return gmail_status(store)


def test_mail_provider(store: SQLiteStore) -> MailProviderStatus:
    return test_gmail_connection(store)
