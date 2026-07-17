"""Core domain models.

These are the internal representations used by the service layer. They are
intentionally decoupled from the API request/response schemas in
`app/api/schemas.py`, following Clean Architecture's separation between the
domain and the interface/adapter layer.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field

from app.domain.enums import AgentAction, MessageRole, PlanStepStatus, SupportedLanguage


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid.uuid4().hex


class Message(BaseModel):
    """A single message in a conversation, mirroring the Responses API shape."""

    role: MessageRole
    content: str
    created_at: datetime = Field(default_factory=_utc_now)


class PlanStep(BaseModel):
    """A single step in the agent's execution plan."""

    step_id: str = Field(default_factory=_new_id)
    description: str
    status: PlanStepStatus = PlanStepStatus.PENDING


class ExecutionPlan(BaseModel):
    """A short plan the agent produces before acting on a request."""

    goal: str
    steps: list[PlanStep] = Field(default_factory=list)

    def mark_completed(self, step_id: str) -> None:
        for step in self.steps:
            if step.step_id == step_id:
                step.status = PlanStepStatus.COMPLETED
                return


class ToolCallRecord(BaseModel):
    """A record of a single tool invocation made during agent execution."""

    tool_name: str
    arguments: dict[str, Any]
    result: str
    created_at: datetime = Field(default_factory=_utc_now)


class AgentRequest(BaseModel):
    """Normalized internal representation of an agent request."""

    action: AgentAction
    language: SupportedLanguage
    code: str = ""
    instructions: str = ""
    session_id: str = Field(default_factory=_new_id)


class AgentResult(BaseModel):
    """The full result of an agent run, including its reasoning artifacts."""

    session_id: str
    action: AgentAction
    language: SupportedLanguage
    plan: ExecutionPlan
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    output: str
    created_at: datetime = Field(default_factory=_utc_now)


class HistoryEntry(BaseModel):
    """A persisted record of a completed agent run, shown in the History tab."""

    entry_id: str = Field(default_factory=_new_id)
    session_id: str
    action: AgentAction
    language: SupportedLanguage
    input_code: str
    instructions: str
    output: str
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_utc_now)


class PromptTemplate(BaseModel):
    """A reusable prompt saved in the Prompt Library."""

    prompt_id: str = Field(default_factory=_new_id)
    title: str
    action: AgentAction
    language: SupportedLanguage
    template: str
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=_utc_now)


class MemorySession(BaseModel):
    """Short-term conversational memory scoped to a single session."""

    session_id: str
    messages: list[Message] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=_utc_now)
