#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


BASE_URL = os.environ.get("MISSION_CONTROL_BACKEND_URL", "http://127.0.0.1:8765").rstrip("/")


def request(method: str, path: str, payload: dict[str, Any] | None = None, timeout: int = 90) -> tuple[int, Any]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=body,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            parsed = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            parsed = raw
        return exc.code, parsed


def summarize(payload: Any) -> str:
    if isinstance(payload, dict):
        for key in ("status", "summary", "message", "currentMode", "detectedDivision"):
            if key in payload and payload[key]:
                return str(payload[key])[:120]
        return ", ".join(list(payload.keys())[:5])
    if isinstance(payload, list):
        return f"{len(payload)} records"
    return str(payload)[:120]


def main() -> int:
    original_mode = None
    original_real_data = None
    try:
        status, settings = request("GET", "/execution-settings", timeout=10)
        if status == 200 and isinstance(settings, dict):
            original_mode = settings.get("mode")
            request("PATCH", "/execution-settings", {"mode": "fallback_only"}, timeout=10)
            print(f"Temporarily set execution mode to fallback_only for smoke speed. Original mode: {original_mode}")
        status, real_data = request("GET", "/real-data-settings", timeout=10)
        if status == 200 and isinstance(real_data, dict):
            original_real_data = {
                "mode": real_data.get("mode"),
                "allowSampleData": real_data.get("allowSampleData"),
                "allowPlaceholderLeads": real_data.get("allowPlaceholderLeads"),
                "allowPlaceholderEcommerceIdeas": real_data.get("allowPlaceholderEcommerceIdeas"),
                "allowSampleMail": real_data.get("allowSampleMail"),
                "requireSourceLabels": real_data.get("requireSourceLabels"),
            }
            request(
                "PATCH",
                "/real-data-settings",
                {
                    "mode": "placeholder_allowed",
                    "allowSampleData": True,
                    "allowPlaceholderLeads": True,
                    "allowPlaceholderEcommerceIdeas": True,
                    "allowSampleMail": True,
                    "requireSourceLabels": True,
                },
                timeout=10,
            )
            print(f"Temporarily allowed placeholder/sample data for smoke workflows. Original mode: {original_real_data.get('mode')}")
    except Exception as exc:  # noqa: BLE001 - smoke setup should continue and report endpoint failures.
        print(f"Warning: could not set fallback_only before smoke test: {exc}")

    checks: list[tuple[str, str, str, dict[str, Any] | None, int]] = [
        ("Health", "GET", "/health", None, 5),
        ("Database status", "GET", "/system/database-status", None, 10),
        ("Integrity check", "GET", "/system/integrity-check", None, 10),
        ("Execution settings", "GET", "/execution-settings", None, 10),
        ("Execution status", "GET", "/execution-status", None, 15),
        ("Alfonzo status", "GET", "/alfonzo/status", None, 20),
        ("OpenAI status", "GET", "/providers/openai/status", None, 10),
        ("OpenAI keychain status", "GET", "/providers/openai/keychain-status", None, 10),
        ("Model roles", "GET", "/model-roles", None, 10),
        ("Cost settings", "GET", "/cost/settings", None, 10),
        ("Cost summary", "GET", "/cost/summary", None, 10),
        ("Real data settings", "GET", "/real-data-settings", None, 10),
        ("Live Operations status", "GET", "/live-operations/status", None, 15),
        (
            "Live Pilot cost preview",
            "POST",
            "/live-operations/preview-run-cost",
            {"selectedRoutines": ["System Health Review"], "mode": "live_pilot"},
            15,
        ),
        ("Source readiness", "GET", "/live-operations/source-readiness", None, 15),
        ("Approval console", "GET", "/approvals/pending", None, 10),
        ("Operations activity summary", "GET", "/operations/activity-summary", None, 10),
        ("Operations live summary", "GET", "/operations/live-summary", None, 10),
        ("Production readiness", "GET", "/system/production-readiness", None, 10),
        ("Tools", "GET", "/tools", None, 10),
        ("Slack status", "GET", "/slack/status", None, 10),
        ("Slack Socket Mode status", "GET", "/slack/socket/status", None, 10),
        ("Slack channel mappings", "GET", "/slack/channel-mappings", None, 10),
        ("Slack messages", "GET", "/slack/messages", None, 10),
        ("Slack commands", "GET", "/slack/commands", None, 10),
        ("Kanban boards", "GET", "/kanban/boards", None, 10),
        ("Kanban default cards", "GET", "/kanban/boards/mission-control-board/cards", None, 10),
        ("Agent workspaces", "GET", "/agent-workspaces", None, 10),
        ("Agent workspace events", "GET", "/agent-workspace-events", None, 10),
        ("Agent artifacts", "GET", "/agent-artifacts", None, 10),
        ("Workflow templates", "GET", "/workflow-templates", None, 10),
        (
            "Local Business Service Pipeline",
            "POST",
            "/workflow-templates/local-business-service-pipeline/start",
            {"goal": "Find a business and prepare a website/social offer.", "city": "Jacksonville", "maxLeads": 1, "mode": "placeholder"},
            90,
        ),
        ("Workflow runs", "GET", "/workflow-runs", None, 10),
        ("Command Center", "POST", "/command-center/submit", {"command": "Check system status."}, 30),
        ("Autonomous run", "POST", "/autonomous/run", {"triggerType": "manual_run"}, 120),
        ("Autonomous stop", "POST", "/autonomous/stop", None, 10),
        ("E-Commerce ideas", "GET", "/ecommerce/ideas", None, 10),
        ("Mail provider status", "GET", "/mail/provider-status", None, 10),
        ("Gmail status", "GET", "/mail/gmail/status", None, 10),
        ("Gmail auth URL", "GET", "/mail/gmail/auth-url", None, 10),
        ("Gmail test", "POST", "/mail/gmail/test", None, 10),
        ("Ollama health", "GET", "/providers/ollama/health", None, 10),
        (
            "Mail/Admin workflow",
            "POST",
            "/workflows/mail-admin-review",
            {"goal": "Review sample admin messages.", "mode": "sample", "maxMessages": 2},
            90,
        ),
        (
            "E-Commerce workflow",
            "POST",
            "/workflows/ecommerce-opportunity-scan",
            {"goal": "Research Etsy product ideas for Printify.", "platformFocus": "printify", "maxIdeas": 2, "mode": "placeholder"},
            120,
        ),
        (
            "Florida workflow",
            "POST",
            "/workflows/florida-business-intelligence-scan",
            {"city": "Jacksonville", "maxLeads": 1, "mode": "placeholder"},
            120,
        ),
    ]

    failures = 0
    print(f"Mission Control smoke test: {BASE_URL}")
    for label, method, path, payload, timeout in checks:
        try:
            status, response = request(method, path, payload, timeout)
            ok = 200 <= status < 300
            if not ok:
                failures += 1
            marker = "PASS" if ok else "FAIL"
            print(f"[{marker}] {label}: HTTP {status} - {summarize(response)}")
        except Exception as exc:  # noqa: BLE001 - this script should report all smoke failures.
            failures += 1
            print(f"[FAIL] {label}: {exc}")

    try:
        card_title = "Smoke Test Card"
        status, card = request(
            "POST",
            "/kanban/boards/mission-control-board/cards",
            {"title": card_title, "description": "Created by smoke test.", "status": "todo", "priority": "low"},
            10,
        )
        if 200 <= status < 300 and isinstance(card, dict) and card.get("id"):
            print(f"[PASS] Kanban card create: HTTP {status} - {card.get('title')}")
            status, updated = request("PATCH", f"/kanban/cards/{card['id']}", {"status": "review"}, 10)
            if 200 <= status < 300:
                print(f"[PASS] Kanban card update: HTTP {status} - {summarize(updated)}")
            else:
                failures += 1
                print(f"[FAIL] Kanban card update: HTTP {status} - {summarize(updated)}")
            status, blocked = request("POST", f"/kanban/cards/{card['id']}/sync-to-slack", None, 10)
            if status in {400, 401, 403, 502}:
                print(f"[PASS] Kanban Slack sync blocked cleanly: HTTP {status} - {summarize(blocked)}")
            elif 200 <= status < 300:
                print(f"[PASS] Kanban Slack sync: HTTP {status} - {summarize(blocked)}")
            else:
                failures += 1
                print(f"[FAIL] Kanban Slack sync blocked path: HTTP {status} - {summarize(blocked)}")
        else:
            failures += 1
            print(f"[FAIL] Kanban card create: HTTP {status} - {summarize(card)}")
    except Exception as exc:  # noqa: BLE001 - report v2.1 dynamic checks without hiding other failures.
        failures += 1
        print(f"[FAIL] Kanban dynamic checks: {exc}")

    try:
        status, blocked = request(
            "POST",
            "/slack/sync-approval",
            {"approvalGateId": "missing-smoke-approval", "channelPurpose": "approvals"},
            10,
        )
        if status in {400, 404}:
            print(f"[PASS] Slack approval sync blocked path: HTTP {status} - {summarize(blocked)}")
        else:
            failures += 1
            print(f"[FAIL] Slack approval sync blocked path: HTTP {status} - {summarize(blocked)}")
    except Exception as exc:  # noqa: BLE001
        failures += 1
        print(f"[FAIL] Slack approval sync blocked path: {exc}")

    if original_mode:
        try:
            request("PATCH", "/execution-settings", {"mode": original_mode}, timeout=10)
            print(f"Restored execution mode to {original_mode}.")
        except Exception as exc:  # noqa: BLE001 - report but keep original test result.
            failures += 1
            print(f"[FAIL] Restore execution mode: {exc}")
    if original_real_data:
        try:
            request("PATCH", "/real-data-settings", original_real_data, timeout=10)
            print(f"Restored real data mode to {original_real_data.get('mode')}.")
        except Exception as exc:  # noqa: BLE001 - report but keep original test result.
            failures += 1
            print(f"[FAIL] Restore real data mode: {exc}")

    if failures:
        print(f"Smoke test failed: {failures} check(s) failed.")
        return 1
    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
