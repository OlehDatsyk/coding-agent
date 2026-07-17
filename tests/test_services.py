"""Tests for the JSON storage backend and the history / prompt library services."""

from __future__ import annotations

from app.core.config import Settings
from app.domain.enums import AgentAction, SupportedLanguage
from app.domain.models import AgentResult, ExecutionPlan
from app.services.history_service import HistoryService
from app.services.prompt_library_service import PromptLibraryService


def test_history_service_records_and_lists_entries(tmp_settings: Settings) -> None:
    service = HistoryService(tmp_settings)
    result = AgentResult(
        session_id="s1",
        action=AgentAction.EXPLAIN,
        language=SupportedLanguage.PYTHON,
        plan=ExecutionPlan(goal="explain code", steps=[]),
        output="This function adds two numbers.",
    )

    entry = service.record(result, input_code="def add(a, b): return a + b", instructions="")
    entries = service.list_entries()

    assert len(entries) == 1
    assert entries[0].entry_id == entry.entry_id
    assert entries[0].output == "This function adds two numbers."


def test_prompt_library_seeds_defaults_and_allows_custom_prompts(tmp_settings: Settings) -> None:
    service = PromptLibraryService(tmp_settings)
    seeded = service.list_all()
    assert len(seeded) >= 1

    from app.domain.models import PromptTemplate

    custom = PromptTemplate(
        title="My custom prompt",
        action=AgentAction.GENERATE,
        language=SupportedLanguage.TYPESCRIPT,
        template="Generate a React hook for X.",
    )
    service.create(custom)

    all_prompts = service.list_all()
    titles = {p.title for p in all_prompts}
    assert "My custom prompt" in titles
