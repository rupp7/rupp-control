from __future__ import annotations

import base64
import json
import os
import re
import time
from email.message import EmailMessage
from pathlib import Path
from typing import Any, Dict, Iterable, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .database import resolve_db_path
from .models import (
    GmailAuthUrlResponse,
    GmailDraftCreateRequest,
    GmailMessageDetail,
    MailDraft,
    MailDraftCreate,
    MailDraftPatch,
    MailMessageSummary,
    MailMessageSummaryCreate,
    MailProviderStatus,
)
from .storage import SQLiteStore
from .utils import now_iso


GMAIL_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GMAIL_TOKEN_URL = "https://oauth2.googleapis.com/token"
GMAIL_API_BASE = "https://gmail.googleapis.com/gmail/v1/users/me"
GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
]
DEFAULT_REDIRECT_URI = "http://127.0.0.1:8765/mail/gmail/oauth-callback"
TOKEN_PATH_ENV = "MISSION_CONTROL_GMAIL_TOKEN_PATH"


class GmailProviderError(RuntimeError):
    def __init__(self, message: str, code: str = "gmail_provider_error") -> None:
        super().__init__(message)
        self.code = code


def gmail_status(store: SQLiteStore) -> MailProviderStatus:
    config = _config()
    if not config["client_id"] or not config["client_secret"]:
        return _save_status(
            store,
            "not_configured",
            "Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET, then restart the backend.",
            scopes=[],
        )
    token = _load_token()
    if token is None:
        return _save_status(
            store,
            "needs_auth",
            "Gmail credentials are configured, but the local OAuth connection has not been completed.",
        )
    connected_email = token.get("connected_email")
    return _save_status(
        store,
        "connected",
        "Gmail OAuth token is stored locally. Read/draft mode is available; sending still requires approval.",
        connected_email=connected_email,
    )


def build_auth_url() -> GmailAuthUrlResponse:
    config = _config()
    if not config["client_id"] or not config["client_secret"]:
        return GmailAuthUrlResponse(
            status="not_configured",
            blocker="Missing GOOGLE_CLIENT_ID or GOOGLE_CLIENT_SECRET. Add them to your backend environment and restart.",
            redirectUri=config["redirect_uri"],
            scopes=GMAIL_SCOPES,
        )
    query = urlencode(
        {
            "client_id": config["client_id"],
            "redirect_uri": config["redirect_uri"],
            "response_type": "code",
            "scope": " ".join(GMAIL_SCOPES),
            "access_type": "offline",
            "prompt": "consent",
            "include_granted_scopes": "true",
        }
    )
    return GmailAuthUrlResponse(
        status="needs_auth",
        authUrl=f"{GMAIL_AUTH_URL}?{query}",
        redirectUri=config["redirect_uri"],
        scopes=GMAIL_SCOPES,
    )


def handle_oauth_callback(store: SQLiteStore, code: str) -> MailProviderStatus:
    config = _config()
    if not config["client_id"] or not config["client_secret"]:
        raise GmailProviderError("Gmail OAuth credentials are not configured.", "missing_oauth_credentials")
    token = _post_form(
        GMAIL_TOKEN_URL,
        {
            "code": code,
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "redirect_uri": config["redirect_uri"],
            "grant_type": "authorization_code",
        },
    )
    token = _with_expiry(token)
    _save_token(token)
    try:
        profile = _gmail_get("/profile")
        token["connected_email"] = profile.get("emailAddress")
        _save_token(token)
    except GmailProviderError:
        pass
    return gmail_status(store)


def disconnect_gmail(store: SQLiteStore) -> MailProviderStatus:
    token_path = _token_path()
    if token_path.exists():
        token_path.unlink()
    return _save_status(
        store,
        "needs_auth" if _config()["client_id"] and _config()["client_secret"] else "not_configured",
        "Gmail local OAuth token removed. No Gmail access is active.",
    )


def test_gmail_connection(store: SQLiteStore) -> MailProviderStatus:
    status = gmail_status(store)
    if status.status != "connected":
        return status.model_copy(update={"error": "Gmail is not connected."})
    try:
        profile = _gmail_get("/profile")
    except GmailProviderError as error:
        return _save_status(store, "error", str(error), error=error.code)
    token = _load_token() or {}
    token["connected_email"] = profile.get("emailAddress")
    _save_token(token)
    return _save_status(
        store,
        "connected",
        "Gmail test succeeded. Recent message reads and draft creation are available.",
        connected_email=profile.get("emailAddress"),
    )


def list_recent_messages(store: SQLiteStore, limit: int = 10) -> list[MailMessageSummary]:
    _require_connected()
    limit = max(1, min(limit, 25))
    result = _gmail_get(f"/messages?{urlencode({'maxResults': limit, 'labelIds': 'INBOX'})}")
    summaries: list[MailMessageSummary] = []
    for item in result.get("messages", []):
        message_id = item.get("id")
        if not message_id:
            continue
        detail = _gmail_get(
            f"/messages/{message_id}?{urlencode([('format', 'metadata'), ('metadataHeaders', 'From'), ('metadataHeaders', 'Subject'), ('metadataHeaders', 'Date')])}"
        )
        summary = _summary_from_gmail_metadata(detail)
        summaries.append(store.save_mail_message_summary(summary))
    return summaries


def get_message_detail(store: SQLiteStore, message_id: str) -> GmailMessageDetail:
    _require_connected()
    detail = _gmail_get(f"/messages/{message_id}?{urlencode({'format': 'full'})}")
    summary = _summary_from_gmail_metadata(detail)
    store.save_mail_message_summary(summary)
    return GmailMessageDetail(
        id=message_id,
        summary=summary,
        bodyPreview=_extract_body_preview(detail),
        headers=_headers(detail),
    )


def create_gmail_draft(store: SQLiteStore, payload: GmailDraftCreateRequest) -> MailDraft:
    _require_connected()
    if payload.localDraftId:
        draft = store.get_mail_draft(payload.localDraftId)
        if draft is None:
            raise GmailProviderError("Local mail draft not found.", "draft_not_found")
    else:
        draft = store.create_mail_draft(
            MailDraftCreate(
                relatedMessageId=payload.relatedMessageId,
                purpose=payload.purpose,
                to=payload.to,
                subject=payload.subject,
                body=payload.body,
                tone=payload.tone,
                status="local_draft",
                approvalRequired=True,
                createdByAgent="Email Draft Agent",
            )
        )
    if not draft.to or not draft.subject or not draft.body:
        raise GmailProviderError("Draft requires to, subject, and body before Gmail draft creation.", "invalid_draft")
    response = _gmail_post("/drafts", {"message": {"raw": _encode_message(draft)}})
    provider_draft_id = response.get("id")
    if not provider_draft_id:
        raise GmailProviderError("Gmail did not return a draft id.", "invalid_response")
    return store.update_mail_draft(
        draft.id,
        MailDraftPatch(providerDraftId=provider_draft_id, status="provider_draft_created"),
    )


def send_approved_gmail_draft(store: SQLiteStore, draft_id: str) -> MailDraft:
    _require_connected()
    draft = store.get_mail_draft(draft_id)
    if draft is None:
        raise GmailProviderError("Mail draft not found.", "draft_not_found")
    if not draft.providerDraftId:
        raise GmailProviderError("No Gmail provider draft id is attached to this local draft.", "missing_provider_draft")
    if not draft.approvalGateId:
        raise GmailProviderError("Send approval has not been requested.", "approval_missing")
    gate = store.get_approval_gate(draft.approvalGateId)
    if gate is None or gate.status != "approved":
        raise GmailProviderError("Sending is blocked until the approval gate is approved.", "approval_required")
    _gmail_post("/drafts/send", {"id": draft.providerDraftId})
    updated = store.update_mail_draft(draft.id, MailDraftPatch(status="sent"))
    if updated is None:
        raise GmailProviderError("Mail draft could not be updated after send.", "draft_update_failed")
    return updated


def _config() -> Dict[str, str]:
    return {
        "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
        "redirect_uri": os.environ.get("GOOGLE_REDIRECT_URI", DEFAULT_REDIRECT_URI),
    }


def _token_path() -> Path:
    configured = os.environ.get(TOKEN_PATH_ENV)
    if configured:
        return Path(configured).expanduser()
    return resolve_db_path().parent / "secrets" / "gmail_token.json"


def _load_token() -> Optional[Dict[str, Any]]:
    path = _token_path()
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def _save_token(token: Dict[str, Any]) -> None:
    path = _token_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(token, indent=2))
    try:
        path.chmod(0o600)
    except OSError:
        pass


def _with_expiry(token: Dict[str, Any]) -> Dict[str, Any]:
    expires_in = int(token.get("expires_in", 3600))
    token["expires_at"] = int(time.time()) + max(60, expires_in - 60)
    return token


def _access_token() -> str:
    token = _load_token()
    if token is None:
        raise GmailProviderError("Gmail is not connected. Complete OAuth first.", "needs_auth")
    if int(token.get("expires_at", 0)) <= int(time.time()):
        token = _refresh_token(token)
    access_token = token.get("access_token")
    if not access_token:
        raise GmailProviderError("Gmail access token is missing.", "invalid_token")
    return access_token


def _refresh_token(token: Dict[str, Any]) -> Dict[str, Any]:
    refresh_token = token.get("refresh_token")
    if not refresh_token:
        raise GmailProviderError("Gmail refresh token is missing. Reconnect Gmail.", "needs_auth")
    config = _config()
    refreshed = _post_form(
        GMAIL_TOKEN_URL,
        {
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        },
    )
    token.update(_with_expiry(refreshed))
    if refresh_token and "refresh_token" not in token:
        token["refresh_token"] = refresh_token
    _save_token(token)
    return token


def _require_connected() -> None:
    if not _config()["client_id"] or not _config()["client_secret"]:
        raise GmailProviderError("Gmail OAuth credentials are not configured.", "not_configured")
    if _load_token() is None:
        raise GmailProviderError("Gmail is not connected. Complete OAuth first.", "needs_auth")


def _gmail_get(path: str) -> Dict[str, Any]:
    return _request_json(f"{GMAIL_API_BASE}{path}", method="GET")


def _gmail_post(path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    return _request_json(f"{GMAIL_API_BASE}{path}", method="POST", payload=payload)


def _post_form(url: str, form: Dict[str, str]) -> Dict[str, Any]:
    data = urlencode(form).encode("utf-8")
    request = Request(url, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    return _open_json(request)


def _request_json(url: str, method: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    headers = {"Authorization": f"Bearer {_access_token()}"}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    request = Request(url, data=data, headers=headers, method=method)
    return _open_json(request)


def _open_json(request: Request) -> Dict[str, Any]:
    try:
        with urlopen(request, timeout=20) as response:
            raw = response.read().decode("utf-8")
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="ignore")
        raise GmailProviderError(_clean_error(body) or f"Gmail API returned HTTP {error.code}.", _code_for_http(error.code)) from error
    except URLError as error:
        raise GmailProviderError(f"Gmail provider connection failed: {error.reason}", "provider_connection_failed") from error
    except TimeoutError as error:
        raise GmailProviderError("Gmail provider request timed out.", "timeout") from error
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError as error:
        raise GmailProviderError("Gmail provider returned invalid JSON.", "invalid_response") from error


def _headers(detail: Dict[str, Any]) -> Dict[str, str]:
    headers = detail.get("payload", {}).get("headers", [])
    return {item.get("name", ""): item.get("value", "") for item in headers if item.get("name")}


def _summary_from_gmail_metadata(detail: Dict[str, Any]) -> MailMessageSummary:
    headers = _headers(detail)
    from_name, from_email = _parse_from(headers.get("From", ""))
    subject = headers.get("Subject") or "(no subject)"
    snippet = _truncate(detail.get("snippet", ""), 500)
    labels = detail.get("labelIds", []) or []
    now = now_iso()
    importance = "high" if "IMPORTANT" in labels else "medium" if "UNREAD" in labels else "unknown"
    return MailMessageSummary(
        id=detail.get("id") or detail.get("providerMessageId") or f"gmail-{now}",
        provider="gmail",
        providerMessageId=detail.get("id"),
        threadId=detail.get("threadId"),
        fromName=from_name,
        fromEmail=from_email,
        subject=subject,
        snippet=snippet,
        receivedAt=headers.get("Date"),
        labels=labels,
        importance=importance,
        category=_category_for(subject, snippet, from_email),
        actionRequired=_looks_action_required(subject, snippet),
        summary=snippet,
        sourceType="gmail",
        createdAt=now,
        updatedAt=now,
    )


def _parse_from(value: str) -> tuple[Optional[str], Optional[str]]:
    match = re.match(r"(?:(.*)\s)?<([^>]+)>", value)
    if match:
        name = (match.group(1) or "").strip().strip('"') or None
        return name, match.group(2)
    return None, value or None


def _category_for(subject: str, snippet: str, from_email: Optional[str]) -> str:
    text = f"{subject} {snippet} {from_email or ''}".lower()
    if any(term in text for term in ["invoice", "payment", "bank", "receipt"]):
        return "finance"
    if any(term in text for term in ["lead", "client", "proposal", "quote"]):
        return "lead"
    if any(term in text for term in ["support", "ticket", "issue"]):
        return "support"
    if any(term in text for term in ["class", "school", "assignment"]):
        return "school"
    return "work"


def _looks_action_required(subject: str, snippet: str) -> bool:
    text = f"{subject} {snippet}".lower()
    return any(term in text for term in ["please", "reply", "respond", "follow up", "deadline", "action required", "confirm", "schedule"])


def _extract_body_preview(detail: Dict[str, Any]) -> str:
    parts = list(_walk_parts(detail.get("payload", {})))
    text_parts = [part for part in parts if part.get("mimeType") == "text/plain"]
    html_parts = [part for part in parts if part.get("mimeType") == "text/html"]
    selected = text_parts[0] if text_parts else html_parts[0] if html_parts else detail.get("payload", {})
    data = selected.get("body", {}).get("data", "")
    if not data:
        return _truncate(detail.get("snippet", ""), 2000)
    try:
        decoded = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", errors="ignore")
    except (ValueError, UnicodeDecodeError):
        decoded = detail.get("snippet", "")
    decoded = re.sub(r"<[^>]+>", " ", decoded)
    decoded = re.sub(r"\s+", " ", decoded).strip()
    return _truncate(decoded, 2000)


def _walk_parts(payload: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    yield payload
    for part in payload.get("parts", []) or []:
        yield from _walk_parts(part)


def _encode_message(draft: MailDraft) -> str:
    message = EmailMessage()
    message["To"] = draft.to
    if draft.cc:
        message["Cc"] = draft.cc
    if draft.bcc:
        message["Bcc"] = draft.bcc
    message["Subject"] = draft.subject
    message.set_content(draft.body)
    return base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8").rstrip("=")


def _save_status(
    store: SQLiteStore,
    status: str,
    notes: str,
    *,
    connected_email: Optional[str] = None,
    scopes: Optional[list[str]] = None,
    error: Optional[str] = None,
) -> MailProviderStatus:
    provider_status = MailProviderStatus(
        id="default",
        provider="gmail",
        status=status,
        connectedEmail=connected_email,
        scopes=scopes if scopes is not None else GMAIL_SCOPES,
        lastCheckedAt=now_iso(),
        error=error,
        notes=notes,
    )
    return store.save_mail_provider_status(provider_status)


def _truncate(value: str, limit: int) -> str:
    value = value or ""
    return value if len(value) <= limit else f"{value[:limit - 3]}..."


def _clean_error(body: str) -> str:
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError:
        return _truncate(body, 300)
    error = parsed.get("error", {})
    if isinstance(error, dict):
        return str(error.get("message") or parsed)
    return str(error or parsed)


def _code_for_http(status_code: int) -> str:
    if status_code in {401, 403}:
        return "authentication_error"
    if status_code == 429:
        return "rate_limited"
    return "provider_error"
