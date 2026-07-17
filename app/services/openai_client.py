"""Thin async wrapper around the OpenAI Responses API.

Keeping all direct SDK usage in one module means the rest of the codebase
never imports `openai` directly, which makes the agent orchestration logic
easy to test with a fake client and easy to port to a different provider
later if needed.
"""

from __future__ import annotations

import json
from typing import Any

from openai import APIError, AsyncOpenAI, OpenAIError

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, LLMProviderError
from app.core.logging import get_logger

logger = get_logger(__name__)


class OpenAIResponsesClient:
    """Wraps `AsyncOpenAI().responses.create` with app-specific defaults."""

    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise ConfigurationError(
                "OPENAI_API_KEY is not set. Add it to your .env file before "
                "starting the server."
            )
        self._settings = settings
        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.openai_request_timeout_seconds,
        )

    async def create_response(
        self,
        *,
        instructions: str,
        input_items: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        previous_response_id: str | None = None,
    ) -> Any:
        """Call the Responses API once and return the raw response object.

        `input_items` follows the Responses API "input" item format, i.e. a
        list of `{"role": ..., "content": ...}` dicts and/or function_call /
        function_call_output items.
        """
        try:
            kwargs: dict[str, Any] = {
                "model": self._settings.openai_model,
                "instructions": instructions,
                "input": input_items,
                "max_output_tokens": self._settings.openai_max_output_tokens,
            }
            if tools:
                kwargs["tools"] = tools
            if previous_response_id:
                kwargs["previous_response_id"] = previous_response_id
            if self._supports_reasoning():
                kwargs["reasoning"] = {"effort": self._settings.openai_reasoning_effort}

            logger.debug("Calling OpenAI Responses API (model=%s)", self._settings.openai_model)
            response = await self._client.responses.create(**kwargs)
            return response
        except APIError as exc:
            logger.exception("OpenAI API error")
            raise LLMProviderError(f"OpenAI API error: {exc}") from exc
        except OpenAIError as exc:
            logger.exception("OpenAI client error")
            raise LLMProviderError(f"OpenAI client error: {exc}") from exc

    def _supports_reasoning(self) -> bool:
        """Only reasoning-capable model families accept the `reasoning` param."""
        model = self._settings.openai_model.lower()
        return model.startswith(("o1", "o3", "o4", "gpt-5"))

    @staticmethod
    def extract_output_text(response: Any) -> str:
        """Extract the concatenated plain-text output from a Responses object."""
        text = getattr(response, "output_text", None)
        if text:
            return text.strip()

        # Fallback: manually walk the output items if output_text is unavailable.
        chunks: list[str] = []
        for item in getattr(response, "output", []) or []:
            if getattr(item, "type", None) != "message":
                continue
            for content in getattr(item, "content", []) or []:
                if getattr(content, "type", None) == "output_text":
                    chunks.append(content.text)
        return "\n".join(chunks).strip()

    @staticmethod
    def extract_function_calls(response: Any) -> list[dict[str, Any]]:
        """Extract any function_call items the model produced, as plain dicts."""
        calls: list[dict[str, Any]] = []
        for item in getattr(response, "output", []) or []:
            if getattr(item, "type", None) != "function_call":
                continue
            try:
                arguments = json.loads(item.arguments) if item.arguments else {}
            except json.JSONDecodeError:
                arguments = {}
            calls.append(
                {
                    "call_id": item.call_id,
                    "name": item.name,
                    "arguments": arguments,
                }
            )
        return calls
