from __future__ import annotations

import os
import shutil
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import List

from .migrations import MIGRATIONS
from .models import BackupResponse, SchemaMigrationRecord
from .utils import now_iso


APP_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = APP_DIR.parent / "data" / "mission_control.db"
LEGACY_DB_PATH = APP_DIR.parent / "mission_control_backend.sqlite3"
BACKUP_DIR_NAME = "backups"


@dataclass
class DatabaseInitResult:
    db_path: Path
    schema_version: int
    applied_migrations: List[SchemaMigrationRecord]
    pending_migrations: List[str]
    warnings: List[str]
    last_initialized_at: str


def resolve_db_path() -> Path:
    configured = os.environ.get("MISSION_CONTROL_DB_PATH")
    return Path(configured).expanduser().resolve() if configured else DEFAULT_DB_PATH.resolve()


def initialize_database(db_path: Path | None = None) -> DatabaseInitResult:
    resolved = (db_path or resolve_db_path()).resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    warnings: List[str] = []
    _migrate_legacy_database(resolved, warnings)

    with sqlite3.connect(resolved) as connection:
        connection.row_factory = sqlite3.Row
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                applied_at TEXT NOT NULL
            )
            """
        )
        applied_versions = {
            int(row["id"]): SchemaMigrationRecord(id=str(row["id"]), name=row["name"], appliedAt=row["applied_at"])
            for row in connection.execute("SELECT id, name, applied_at FROM schema_migrations ORDER BY id")
        }
        for migration in MIGRATIONS:
            if migration.version in applied_versions:
                continue
            try:
                migration.apply(connection)
                applied_at = now_iso()
                connection.execute(
                    "INSERT INTO schema_migrations (id, name, applied_at) VALUES (?, ?, ?)",
                    (migration.version, migration.name, applied_at),
                )
                applied_versions[migration.version] = SchemaMigrationRecord(
                    id=str(migration.version),
                    name=migration.name,
                    appliedAt=applied_at,
                )
            except Exception as exc:  # noqa: BLE001
                connection.rollback()
                raise RuntimeError(
                    f"Database migration {migration.version} ({migration.name}) failed: {exc}"
                ) from exc

    last_initialized_at = now_iso()
    return DatabaseInitResult(
        db_path=resolved,
        schema_version=max((migration.version for migration in MIGRATIONS), default=0),
        applied_migrations=[applied_versions[key] for key in sorted(applied_versions)],
        pending_migrations=[
            f"{migration.version}:{migration.name}"
            for migration in MIGRATIONS
            if migration.version not in applied_versions
        ],
        warnings=warnings,
        last_initialized_at=last_initialized_at,
    )


def get_backup_dir(db_path: Path) -> Path:
    return db_path.parent / BACKUP_DIR_NAME


def create_database_backup(db_path: Path) -> BackupResponse:
    backup_dir = get_backup_dir(db_path)
    backup_dir.mkdir(parents=True, exist_ok=True)
    created_at = now_iso()
    backup_path = backup_dir / f"mission_control_{created_at.replace(':', '-').replace('+', '_')}.db"
    with sqlite3.connect(db_path) as source, sqlite3.connect(backup_path) as destination:
        source.backup(destination)
    return BackupResponse(
        success=True,
        backupPath=str(backup_path),
        createdAt=created_at,
        sizeBytes=backup_path.stat().st_size,
    )


def _migrate_legacy_database(target_path: Path, warnings: List[str]) -> None:
    if target_path.exists() or not LEGACY_DB_PATH.exists():
        return
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(LEGACY_DB_PATH, target_path)
    warnings.append(
        f"Copied legacy database from {LEGACY_DB_PATH} to {target_path} before applying migrations."
    )
