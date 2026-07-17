"""Shared pytest fixtures."""

from __future__ import annotations

import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest

from app.core.config import Settings, get_settings


@pytest.fixture
def tmp_settings(tmp_path: Path) -> Iterator[Settings]:
    """A Settings instance pointed at a throwaway temp data directory."""
    get_settings.cache_clear()
    settings = Settings(
        openai_api_key="test-key-not-real",
        data_dir=tmp_path / "data",
        history_dir=tmp_path / "data" / "history",
        prompts_dir=tmp_path / "data" / "prompts",
        memory_dir=tmp_path / "data" / "memory",
    )
    settings.ensure_directories()
    yield settings
    shutil.rmtree(tmp_path, ignore_errors=True)
