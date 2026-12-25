"""API-facing request/response schemas.

Kept separate from `app/domain/models.py` so the HTTP contract can evolve
independently of internal domain models (Clean Architecture boundary).
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import AgentAction, PlanStepStatus, SupportedLanguage


class AgentRunRequest(BaseModel):
    """Request body for POST /api/agent/run."""

    action: AgentAction
    language: SupportedLanguage
    code: str = Field(default="", max_length=50_000)
    instructions: str = Field(default="", max_length=4_000)
    session_id: str | None = Field(
        default=None, description="Reuse an existing session for memory continuity."
    )


class PlanStepResponse(BaseModel):
    step_id: str
    description: str
    status: PlanStepStatus


class ToolCallResponse(BaseModel):
    tool_name: str
    arguments: dict
    result: str
    created_at: datetime


class AgentRunResponse(BaseModel):
    session_id: str
    action: AgentAction
    language: SupportedLanguage
    plan: list[PlanStepResponse]
    tool_calls: list[ToolCallResponse]
    output: str
    created_at: datetime


class HistoryEntryResponse(BaseModel):
    entry_id: str
    session_id: str
    action: AgentAction
    language: SupportedLanguage
    input_code: str
    instructions: str
    output: str
    tool_calls: list[ToolCallResponse]
    created_at: datetime


class PromptTemplateCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    action: AgentAction
    language: SupportedLanguage
    template: str = Field(min_length=1, max_length=4_000)
    tags: list[str] = Field(default_factory=list)


class PromptTemplateResponse(BaseModel):
    prompt_id: str
    title: str
    action: AgentAction
    language: SupportedLanguage
    template: str
    tags: list[str]
    created_at: datetime


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None


class HealthResponse(BaseModel):
    status: str
    app_name: str
    app_env: str
    openai_configured: bool
