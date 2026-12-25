"""Service for managing the reusable Prompt Library."""

from __future__ import annotations

from app.core.config import Settings
from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.domain.enums import AgentAction, SupportedLanguage
from app.domain.models import PromptTemplate
from app.infrastructure.storage.json_store import JsonFileStore

logger = get_logger(__name__)

_DEFAULT_PROMPTS: list[dict[str, object]] = [
    {
        "title": "Explain like I'm new to this codebase",
        "action": AgentAction.EXPLAIN.value,
        "language": SupportedLanguage.PYTHON.value,
        "template": "Explain what this code does, step by step, assuming I have never seen this file before.",
        "tags": ["onboarding", "beginner"],
    },
    {
        "title": "Security-focused review",
        "action": AgentAction.REVIEW.value,
        "language": SupportedLanguage.PYTHON.value,
        "template": (
            "Review this code specifically for security vulnerabilities (injection, "
            "unsafe deserialization, secrets handling) and suggest fixes."
        ),
        "tags": ["security", "review"],
    },
    {
        "title": "Refactor for readability",
        "action": AgentAction.REFACTOR.value,
        "language": SupportedLanguage.JAVASCRIPT.value,
        "template": (
            "Refactor this code to improve readability and reduce duplication "
            "without changing its behavior."
        ),
        "tags": ["readability", "clean-code"],
    },
    {
        "title": "Generate unit tests with edge cases",
        "action": AgentAction.WRITE_TESTS.value,
        "language": SupportedLanguage.PYTHON.value,
        "template": "Write unit tests for this code, including edge cases and failure paths, using pytest.",
        "tags": ["testing", "pytest"],
    },
]


class PromptLibraryService:
    """Persists and retrieves reusable prompt templates."""

    def __init__(self, settings: Settings, store: JsonFileStore | None = None) -> None:
        self._store = store or JsonFileStore(settings.prompts_dir)
        self._seed_defaults_if_empty()

    def _seed_defaults_if_empty(self) -> None:
        if self._store.list_all():
            return
        for raw in _DEFAULT_PROMPTS:
            template = PromptTemplate.model_validate(raw)
            self._store.save(template.prompt_id, template.model_dump(mode="json"))
        logger.info("Seeded prompt library with %d default templates", len(_DEFAULT_PROMPTS))

    def create(self, template: PromptTemplate) -> PromptTemplate:
        self._store.save(template.prompt_id, template.model_dump(mode="json"))
        return template

    def list_all(self) -> list[PromptTemplate]:
        return [PromptTemplate.model_validate(raw) for raw in self._store.list_all()]

    def get(self, prompt_id: str) -> PromptTemplate:
        raw = self._store.try_load(prompt_id)
        if raw is None:
            raise NotFoundError(f"Prompt {prompt_id} not found")
        return PromptTemplate.model_validate(raw)

    def delete(self, prompt_id: str) -> None:
        self._store.delete(prompt_id)
