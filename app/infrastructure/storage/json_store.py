"""Lightweight JSON-file storage backend.

The project intentionally avoids a database dependency (SQLite/Postgres) to
keep the footprint small and the setup beginner-friendly: no migrations, no
drivers, nothing to install beyond the Python standard library. Each
"collection" (history, prompts, memory) is stored as a directory of one JSON
file per record, which keeps writes atomic and diffs readable.

For a production deployment with concurrent multi-worker access, swap this
out for a real database behind the same repository interface used by the
services layer.
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from app.core.exceptions import NotFoundError, StorageError
from app.core.logging import get_logger

logger = get_logger(__name__)


class JsonFileStore:
    """A simple, thread-safe, per-record JSON file store.

    Each record is written to `<directory>/<record_id>.json`. A single
    process-wide lock per store instance keeps concurrent writes from
    corrupting files; this is sufficient for the single-worker dev/beginner
    deployment this project targets.
    """

    def __init__(self, directory: Path) -> None:
        self._directory = directory
        self._lock = threading.Lock()
        self._directory.mkdir(parents=True, exist_ok=True)

    def _path_for(self, record_id: str) -> Path:
        safe_id = "".join(c for c in record_id if c.isalnum() or c in ("-", "_"))
        if not safe_id:
            raise StorageError(f"Invalid record id: {record_id!r}")
        return self._directory / f"{safe_id}.json"

    def save(self, record_id: str, data: dict[str, Any]) -> None:
        path = self._path_for(record_id)
        try:
            with self._lock:
                tmp_path = path.with_suffix(".tmp")
                tmp_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
                tmp_path.replace(path)
        except OSError as exc:
            logger.exception("Failed to write record %s", record_id)
            raise StorageError(f"Could not persist record {record_id}") from exc

    def load(self, record_id: str) -> dict[str, Any]:
        path = self._path_for(record_id)
        if not path.exists():
            raise NotFoundError(f"Record {record_id} not found")
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.exception("Failed to read record %s", record_id)
            raise StorageError(f"Could not read record {record_id}") from exc

    def try_load(self, record_id: str) -> dict[str, Any] | None:
        try:
            return self.load(record_id)
        except NotFoundError:
            return None

    def delete(self, record_id: str) -> None:
        path = self._path_for(record_id)
        with self._lock:
            path.unlink(missing_ok=True)

    def list_all(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for path in sorted(self._directory.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                records.append(json.loads(path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                logger.warning("Skipping unreadable record file: %s", path)
                continue
        return records
