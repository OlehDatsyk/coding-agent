"""Application-wide custom exceptions.

Using explicit exception types (instead of raising generic `Exception` or
`HTTPException` deep in the service layer) keeps the domain/service layers
free of FastAPI/HTTP concerns. The API layer is responsible for translating
these into proper HTTP responses.
"""

from __future__ import annotations


class CodingAgentError(Exception):
    """Base class for all application-specific errors."""


class ConfigurationError(CodingAgentError):
    """Raised when required configuration (e.g. an API key) is missing."""


class UnsupportedLanguageError(CodingAgentError):
    """Raised when a request targets a language the agent doesn't support."""


class LLMProviderError(CodingAgentError):
    """Raised when the OpenAI API call fails or returns an unusable response."""


class ToolExecutionError(CodingAgentError):
    """Raised when a tool invoked by the agent fails to execute."""


class NotFoundError(CodingAgentError):
    """Raised when a requested resource (history item, prompt, etc.) is missing."""


class StorageError(CodingAgentError):
    """Raised when reading/writing persisted data fails."""
