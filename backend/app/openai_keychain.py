from __future__ import annotations

import os
import platform
import subprocess

from .models import OpenAIKeychainStatus

KEYCHAIN_SERVICE = "mission-control-openai-api-key"
KEYCHAIN_ACCOUNT = "mission-control"


def env_key_present() -> bool:
    return bool(os.environ.get("OPENAI_API_KEY"))


def get_openai_api_key() -> str | None:
    env_key = os.environ.get("OPENAI_API_KEY")
    if env_key:
        return env_key
    return _read_keychain_key()


def keychain_status() -> OpenAIKeychainStatus:
    if env_key_present():
        return OpenAIKeychainStatus(
            supported=_is_macos(),
            stored=True,
            source="environment",
            detail="OPENAI_API_KEY is present in the backend environment. The key is not stored in SQLite.",
        )
    if not _is_macos():
        return OpenAIKeychainStatus(
            supported=False,
            stored=False,
            source="none",
            detail="Secure in-app key storage is only implemented through macOS Keychain. Use OPENAI_API_KEY on this platform.",
        )
    if _read_keychain_key():
        return OpenAIKeychainStatus(
            supported=True,
            stored=True,
            source="keychain",
            detail="An OpenAI key is stored in macOS Keychain for the local backend user. It is not stored in SQLite.",
        )
    return OpenAIKeychainStatus(
        supported=True,
        stored=False,
        source="none",
        detail="No OpenAI key found. Add OPENAI_API_KEY or store one in macOS Keychain from Live Operations Setup.",
    )


def store_openai_api_key(api_key: str) -> OpenAIKeychainStatus:
    if not _is_macos():
        raise RuntimeError("macOS Keychain storage is not available on this platform.")
    cleaned = api_key.strip()
    if not cleaned.startswith("sk-"):
        raise ValueError("OpenAI API key should start with 'sk-'.")
    command = [
        "security",
        "add-generic-password",
        "-U",
        "-a",
        KEYCHAIN_ACCOUNT,
        "-s",
        KEYCHAIN_SERVICE,
        "-w",
        cleaned,
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=10)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "macOS Keychain rejected the key.")
    return keychain_status()


def delete_openai_api_key() -> OpenAIKeychainStatus:
    if not _is_macos():
        raise RuntimeError("macOS Keychain storage is not available on this platform.")
    subprocess.run(
        ["security", "delete-generic-password", "-a", KEYCHAIN_ACCOUNT, "-s", KEYCHAIN_SERVICE],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return keychain_status()


def _is_macos() -> bool:
    return platform.system() == "Darwin"


def _read_keychain_key() -> str | None:
    if not _is_macos():
        return None
    result = subprocess.run(
        ["security", "find-generic-password", "-a", KEYCHAIN_ACCOUNT, "-s", KEYCHAIN_SERVICE, "-w"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if result.returncode != 0:
        return None
    key = result.stdout.strip()
    return key or None
