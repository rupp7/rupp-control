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
    try:
        status, settings = request("GET", "/execution-settings", timeout=10)
        if status == 200 and isinstance(settings, dict):
            original_mode = settings.get("mode")
            request("PATCH", "/execution-settings", {"mode": "fallback_only"}, timeout=10)
            print(f"Temporarily set execution mode to fallback_only for smoke speed. Original mode: {original_mode}")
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
        ("Model roles", "GET", "/model-roles", None, 10),
        ("Cost settings", "GET", "/cost/settings", None, 10),
        ("Cost summary", "GET", "/cost/summary", None, 10),
        ("Real data settings", "GET", "/real-data-settings", None, 10),
        ("Tools", "GET", "/tools", None, 10),
        ("Command Center", "POST", "/command-center/submit", {"command": "Check system status."}, 30),
        ("Autonomous run", "POST", "/autonomous/run", {"triggerType": "manual_run"}, 120),
        ("Autonomous stop", "POST", "/autonomous/stop", None, 10),
        ("E-Commerce ideas", "GET", "/ecommerce/ideas", None, 10),
        ("Mail provider status", "GET", "/mail/provider-status", None, 10),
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

    if original_mode:
        try:
            request("PATCH", "/execution-settings", {"mode": original_mode}, timeout=10)
            print(f"Restored execution mode to {original_mode}.")
        except Exception as exc:  # noqa: BLE001 - report but keep original test result.
            failures += 1
            print(f"[FAIL] Restore execution mode: {exc}")

    if failures:
        print(f"Smoke test failed: {failures} check(s) failed.")
        return 1
    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
