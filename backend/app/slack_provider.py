from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List

from .models import (
    ApprovalGate,
    SlackChannelMapping,
    SlackCommandRecord,
    SlackMessageRecord,
    SlackProviderStatus,
    SlackSocketStatus,
)
from .storage import SQLiteStore
from .utils import new_id, now_iso


SLACK_API_BASE = "https://slack.com/api"


class SlackProviderError(RuntimeError):
    def __init__(self, message: str, code: str = "slack_provider_error") -> None:
        super().__init__(message)
        self.code = code


def token_config() -> Dict[str, str | bool | None]:
    bot_token = os.environ.get("SLACK_BOT_TOKEN")
    app_token = os.environ.get("SLACK_APP_TOKEN")
    signing_secret = os.environ.get("SLACK_SIGNING_SECRET")
    socket_enabled = os.environ.get("SLACK_SOCKET_MODE_ENABLED", "").lower() in {"1", "true", "yes", "on"}
    workspace_name = os.environ.get("SLACK_DEFAULT_WORKSPACE_NAME")
    return {
        "bot_token": bot_token,
        "app_token": app_token,
        "signing_secret": signing_secret,
        "socket_enabled": socket_enabled,
        "workspace_name": workspace_name,
    }


def slack_status(store: SQLiteStore, check_remote: bool = False) -> SlackProviderStatus:
    config = token_config()
    now = now_iso()
    if not config["bot_token"]:
        status = SlackProviderStatus(
            status="not_configured",
            workspaceName=config["workspace_name"] if isinstance(config["workspace_name"], str) else None,
            socketModeEnabled=bool(config["socket_enabled"]),
            socketModeConnected=False,
            lastCheckedAt=now,
            error="Set SLACK_BOT_TOKEN to enable Slack. Optional: SLACK_APP_TOKEN and SLACK_SOCKET_MODE_ENABLED=true for Socket Mode.",
        )
        return store.save_slack_provider_status(status)

    status_value = "configured"
    bot_user_id = None
    workspace_name = config["workspace_name"] if isinstance(config["workspace_name"], str) else None
    error = None
    if check_remote:
        try:
            payload = _slack_api("auth.test", config["bot_token"], {})
            status_value = "connected"
            bot_user_id = payload.get("user_id")
            workspace_name = payload.get("team") or workspace_name
        except SlackProviderError as exc:
            status_value = "error"
            error = str(exc)

    status = SlackProviderStatus(
        status=status_value,
        workspaceName=workspace_name,
        botUserId=bot_user_id,
        socketModeEnabled=bool(config["socket_enabled"]),
        socketModeConnected=False,
        lastCheckedAt=now,
        error=error,
    )
    return store.save_slack_provider_status(status)


def test_slack(store: SQLiteStore) -> SlackProviderStatus:
    return slack_status(store, check_remote=True)


def list_channels(store: SQLiteStore, limit: int = 100) -> List[Dict[str, Any]]:
    config = token_config()
    if not config["bot_token"]:
        raise SlackProviderError("Slack is not configured. Set SLACK_BOT_TOKEN first.", "not_configured")
    payload = _slack_api(
        "conversations.list",
        config["bot_token"],
        {"limit": limit, "types": "public_channel,private_channel"},
    )
    channels = payload.get("channels", [])
    if not isinstance(channels, list):
        return []
    return [
        {
            "id": channel.get("id"),
            "name": channel.get("name"),
            "isPrivate": bool(channel.get("is_private")),
            "isMember": bool(channel.get("is_member")),
        }
        for channel in channels
        if isinstance(channel, dict)
    ]


def post_message(
    store: SQLiteStore,
    channel_id: str,
    text: str,
    *,
    channel_name: str = "",
    message_type: str = "test",
    related_agent_name: str | None = None,
    related_workflow_run_id: str | None = None,
    related_approval_gate_id: str | None = None,
    blocks: List[Dict[str, Any]] | None = None,
) -> SlackMessageRecord:
    config = token_config()
    now = now_iso()
    if not config["bot_token"]:
        record = SlackMessageRecord(
            id=new_id(),
            slackChannelId=channel_id or "not_configured",
            slackChannelName=channel_name,
            slackMessageTs=None,
            relatedAgentName=related_agent_name,
            relatedWorkflowRunId=related_workflow_run_id,
            relatedApprovalGateId=related_approval_gate_id,
            messageType=message_type,
            direction="outbound",
            status="failed",
            preview=_preview(text),
            createdAt=now,
        )
        store.save_slack_message_record(record)
        raise SlackProviderError("Slack is not configured. Message was not posted.", "not_configured")

    body: Dict[str, Any] = {"channel": channel_id, "text": text}
    if blocks:
        body["blocks"] = blocks

    try:
        payload = _slack_api("chat.postMessage", config["bot_token"], body)
        status = "sent"
        message_ts = str(payload.get("ts") or "")
    except SlackProviderError:
        status = "failed"
        message_ts = None
        raise
    finally:
        record = SlackMessageRecord(
            id=new_id(),
            slackChannelId=channel_id,
            slackChannelName=channel_name,
            slackMessageTs=message_ts if "message_ts" in locals() else None,
            relatedAgentName=related_agent_name,
            relatedWorkflowRunId=related_workflow_run_id,
            relatedApprovalGateId=related_approval_gate_id,
            messageType=message_type,
            direction="outbound",
            status=status if "status" in locals() else "failed",
            preview=_preview(text),
            createdAt=now,
        )
        store.save_slack_message_record(record)

    return record


def post_test_message(store: SQLiteStore, channel_id: str, text: str) -> SlackMessageRecord:
    mapping = _mapping_for_channel(store, channel_id)
    return post_message(
        store,
        channel_id,
        text,
        channel_name=mapping.slackChannelName if mapping else "",
        message_type="test",
    )


def sync_agent_event(store: SQLiteStore, event_id: str, mapping: SlackChannelMapping) -> SlackMessageRecord:
    event = next((item for item in store.list_agent_workspace_events() if item.id == event_id), None)
    if event is None:
        raise SlackProviderError("Agent workspace event was not found.", "not_found")
    if not mapping.enabled or not mapping.postAgentUpdates:
        raise SlackProviderError("Channel mapping is disabled for agent updates.", "mapping_disabled")
    text = f"*{event.agentName}* {event.title}\n{event.description}"
    return post_message(
        store,
        mapping.slackChannelId,
        text,
        channel_name=mapping.slackChannelName,
        message_type="agent_event",
        related_agent_name=event.agentName,
        related_workflow_run_id=event.relatedMissionPlanId,
        blocks=_event_blocks(event.agentName, event.title, event.description, event.division),
    )


def sync_approval(store: SQLiteStore, gate: ApprovalGate, mapping: SlackChannelMapping) -> SlackMessageRecord:
    if not mapping.enabled or not mapping.postApprovals:
        raise SlackProviderError("Channel mapping is disabled for approvals.", "mapping_disabled")
    text = f"*Approval requested*: {gate.requestedAction}\nRisk: {gate.riskLevel} | Gate: `{gate.id}`"
    return post_message(
        store,
        mapping.slackChannelId,
        text,
        channel_name=mapping.slackChannelName,
        message_type="approval",
        related_agent_name=gate.requestingAgent,
        related_approval_gate_id=gate.id,
        blocks=_approval_blocks(gate),
    )


def record_inbound_command(store: SQLiteStore, channel_id: str, user_id: str, text: str) -> SlackCommandRecord:
    command_type = classify_slack_command(text)
    blocked = _is_risky_slack_command(text)
    record = SlackCommandRecord(
        id=new_id(),
        channelId=channel_id,
        userId=user_id,
        text=text,
        commandType=command_type,
        status="blocked" if blocked else "received",
        responseSummary=(
            "Blocked because Slack commands cannot execute external, paid, destructive, send, publish, or trade actions."
            if blocked
            else "Command recorded for Alfonzo review."
        ),
        createdAt=now_iso(),
    )
    return store.save_slack_command_record(record)


def socket_status() -> SlackSocketStatus:
    config = token_config()
    enabled = bool(config["socket_enabled"])
    configured = bool(config["bot_token"] and config["app_token"] and enabled)
    return SlackSocketStatus(
        enabled=enabled,
        configured=configured,
        connected=False,
        status="stub_ready" if configured else "not_configured",
        detail=(
            "Socket Mode credentials are present, but the local listener is not started in this safe foundation build."
            if configured
            else "Set SLACK_SOCKET_MODE_ENABLED=true plus SLACK_APP_TOKEN and SLACK_BOT_TOKEN to prepare Socket Mode."
        ),
    )


def classify_slack_command(text: str) -> str:
    lowered = text.lower()
    if "approval" in lowered or "approve" in lowered or "reject" in lowered:
        return "approval_response"
    if "run" in lowered or "workflow" in lowered or "pipeline" in lowered:
        return "workflow_request"
    if "agent" in lowered or "what are agents" in lowered:
        return "agent_question"
    if "alfonzo" in lowered or "status" in lowered or "summarize" in lowered:
        return "alfonzo_command"
    return "unknown"


def _is_risky_slack_command(text: str) -> bool:
    lowered = text.lower()
    risky_terms = ["send email", "send outreach", "publish", "spend", "buy", "purchase", "trade", "delete", "contact lead"]
    return any(term in lowered for term in risky_terms)


def _mapping_for_channel(store: SQLiteStore, channel_id: str) -> SlackChannelMapping | None:
    return next((mapping for mapping in store.list_slack_channel_mappings() if mapping.slackChannelId == channel_id), None)


def _slack_api(method: str, token: str | bool | None, payload: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(token, str) or not token:
        raise SlackProviderError("Slack bot token is missing.", "not_configured")
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        f"{SLACK_API_BASE}/{method}",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=8) as response:  # noqa: S310 - Slack API endpoint is fixed.
            parsed = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SlackProviderError(f"Slack API returned HTTP {exc.code}.", "provider_error") from exc
    except urllib.error.URLError as exc:
        raise SlackProviderError("Slack API request failed. Check network and credentials.", "provider_error") from exc
    except TimeoutError as exc:
        raise SlackProviderError("Slack API request timed out.", "timeout") from exc

    if not parsed.get("ok"):
        error = str(parsed.get("error") or "unknown_error")
        code = "authentication_error" if error in {"invalid_auth", "not_authed", "token_revoked"} else "provider_error"
        raise SlackProviderError(f"Slack API error: {error}", code)
    return parsed


def _event_blocks(agent_name: str, title: str, description: str, division: str) -> List[Dict[str, Any]]:
    return [
        {"type": "header", "text": {"type": "plain_text", "text": title[:150]}},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Agent*\n{agent_name}"},
                {"type": "mrkdwn", "text": f"*Division*\n{division}"},
            ],
        },
        {"type": "context", "elements": [{"type": "mrkdwn", "text": _preview(description, 240)}]},
    ]


def _approval_blocks(gate: ApprovalGate) -> List[Dict[str, Any]]:
    return [
        {"type": "header", "text": {"type": "plain_text", "text": "Mission Control Approval Requested"}},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Action*\n{gate.requestedAction[:120]}"},
                {"type": "mrkdwn", "text": f"*Risk*\n{gate.riskLevel}"},
                {"type": "mrkdwn", "text": f"*Agent*\n{gate.requestingAgent}"},
                {"type": "mrkdwn", "text": f"*Division*\n{gate.division}"},
            ],
        },
        {"type": "context", "elements": [{"type": "mrkdwn", "text": f"Gate `{gate.id}`. Approve or reject inside Mission Control."}]},
    ]


def _preview(text: str, limit: int = 240) -> str:
    compact = " ".join(text.split())
    return compact if len(compact) <= limit else f"{compact[: limit - 1]}…"
