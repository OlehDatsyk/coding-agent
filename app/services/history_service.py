"""Service for persisting and retrieving agent run history."""

from __future__ import annotations

from app.core.config import Settings
from app.core.logging import get_logger
from app.domain.models import AgentResult, HistoryEntry
from app.infrastructure.storage.json_store import JsonFileStore

logger = get_logger(__name__)


class HistoryService:
    """Persists completed agent runs for display in the History tab."""

    def __init__(self, settings: Settings, store: JsonFileStore | None = None) -> None:
        self._store = store or JsonFileStore(settings.history_dir)

    def record(self, result: AgentResult, input_code: str, instructions: str) -> HistoryEntry:
        entry = HistoryEntry(
            session_id=result.session_id,
            action=result.action,
            language=result.language,
            input_code=input_code,
            instructions=instructions,
            output=result.output,
            tool_calls=result.tool_calls,
        )
        self._store.save(entry.entry_id, entry.model_dump(mode="json"))
        logger.info("Recorded history entry %s (action=%s)", entry.entry_id, entry.action.value)
        return entry

    def list_entries(self, limit: int = 50) -> list[HistoryEntry]:
        raw_entries = self._store.list_all()[:limit]
        return [HistoryEntry.model_validate(raw) for raw in raw_entries]

    def get_entry(self, entry_id: str) -> HistoryEntry:
        from app.core.exceptions import NotFoundError

        raw = self._store.try_load(entry_id)
        if raw is None:
            raise NotFoundError(f"History entry {entry_id} not found")
        return HistoryEntry.model_validate(raw)

    def delete_entry(self, entry_id: str) -> None:
        self._store.delete(entry_id)
