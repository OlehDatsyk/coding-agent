"""FastAPI dependency-injection providers.

Services are constructed once per process (cached) and shared across
requests; they hold no per-request mutable state, so this is safe.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.services.agent_service import AgentService
from app.services.history_service import HistoryService
from app.services.memory_service import MemoryService
from app.services.openai_client import OpenAIResponsesClient
from app.services.prompt_library_service import PromptLibraryService


@lru_cache
def get_memory_service() -> MemoryService:
    return MemoryService(get_settings())


@lru_cache
def get_history_service() -> HistoryService:
    return HistoryService(get_settings())


@lru_cache
def get_prompt_library_service() -> PromptLibraryService:
    return PromptLibraryService(get_settings())


@lru_cache
def get_llm_client() -> OpenAIResponsesClient:
    return OpenAIResponsesClient(get_settings())


@lru_cache
def get_agent_service() -> AgentService:
    return AgentService(get_settings(), get_llm_client(), get_memory_service())


SettingsDep = Annotated[Settings, Depends(get_settings)]
AgentServiceDep = Annotated[AgentService, Depends(get_agent_service)]
HistoryServiceDep = Annotated[HistoryService, Depends(get_history_service)]
PromptLibraryServiceDep = Annotated[PromptLibraryService, Depends(get_prompt_library_service)]
MemoryServiceDep = Annotated[MemoryService, Depends(get_memory_service)]
