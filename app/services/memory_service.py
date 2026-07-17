"""Short-term conversational memory service.

Each session's message history is persisted as a small JSON file so the
agent can maintain context across multiple requests in the same session
(e.g. "refactor this" followed by "now write tests for it"), and so memory
survives a server restart during local development.
"""

from __future__ import annotations

from app.core.config import Settings
from app.core.logging import get_logger
from app.domain.enums import MessageRole
from app.domain.models import MemorySession, Message
from app.infrastructure.storage.json_store import JsonFileStore

logger = get_logger(__name__)


class MemoryService:
    """Reads and writes bounded per-session conversational memory."""

    def __init__(self, settings: Settings, store: JsonFileStore | None = None) -> None:
        self._settings = settings
        self._store = store or JsonFileStore(settings.memory_dir)

    def get_session(self, session_id: str) -> MemorySession:
        raw = self._store.try_load(session_id)
        if raw is None:
            return MemorySession(session_id=session_id)
        return MemorySession.model_validate(raw)

    def append_message(self, session_id: str, role: MessageRole, content: str) -> MemorySession:
        session = self.get_session(session_id)
        session.messages.append(Message(role=role, content=content))
        # Keep memory bounded so prompts don't grow unbounded over a long session.
        max_messages = self._settings.max_memory_messages
        if len(session.messages) > max_messages:
            session.messages = session.messages[-max_messages:]
        self._store.save(session_id, session.model_dump(mode="json"))
        return session

    def clear_session(self, session_id: str) -> None:
        self._store.delete(session_id)

    def as_prompt_context(self, session_id: str) -> str:
        """Render prior session messages as a compact text block for the model."""
        session = self.get_session(session_id)
        if not session.messages:
            return ""
        lines = [f"{m.role.value.upper()}: {m.content}" for m in session.messages[-6:]]
        return "Recent conversation context:\n" + "\n".join(lines)
