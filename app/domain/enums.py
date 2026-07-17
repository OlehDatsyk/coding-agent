"""Domain-level enumerations shared across the application."""

from __future__ import annotations

from enum import StrEnum


class SupportedLanguage(StrEnum):
    """Programming languages the agent knows how to work with."""

    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    HTML = "html"
    CSS = "css"


class AgentAction(StrEnum):
    """The seven core capabilities the coding agent exposes."""

    EXPLAIN = "explain"
    REVIEW = "review"
    REFACTOR = "refactor"
    GENERATE = "generate"
    DEBUG = "debug"
    WRITE_TESTS = "write_tests"
    GENERATE_DOCS = "generate_docs"


class MessageRole(StrEnum):
    """Roles within a conversation, mirrored from the OpenAI Responses API."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class PlanStepStatus(StrEnum):
    """Lifecycle status of a single step within an agent execution plan."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
