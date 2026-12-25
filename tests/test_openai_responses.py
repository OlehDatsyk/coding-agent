"""Run the agent end to end through the real OpenAI SDK against a fake server.

The rest of the suite never calls OpenAIResponsesClient, so it cannot notice
when the installed openai package lacks the Responses API the agent uses.
Here httpx.MockTransport answers the way the Responses API does.
"""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest
from openai import AsyncOpenAI

from app.core.config import Settings
from app.core.exceptions import LLMProviderError
from app.domain.enums import AgentAction, SupportedLanguage
from app.domain.models import AgentRequest
from app.services.agent_service import AgentService
from app.services.memory_service import MemoryService
from app.services.openai_client import OpenAIResponsesClient

Handler = Callable[[httpx.Request], httpx.Response]


def _response(response_id: str, output: list[dict]) -> dict:
    return {
        "id": response_id,
        "object": "response",
        "created_at": 1700000000,
        "status": "completed",
        "model": "gpt-4.1-mini",
        "output": output,
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def _message(text: str) -> dict:
    return {
        "type": "message",
        "id": "msg_1",
        "status": "completed",
        "role": "assistant",
        "content": [{"type": "output_text", "text": text, "annotations": []}],
    }


def _function_call(name: str, arguments: dict) -> dict:
    return {
        "type": "function_call",
        "id": "fc_1",
        "call_id": "call_1",
        "name": name,
        "arguments": json.dumps(arguments),
        "status": "completed",
    }


def _llm(settings: Settings, handler: Handler) -> tuple[OpenAIResponsesClient, list[dict]]:
    bodies: list[dict] = []

    def record(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/responses"
        bodies.append(json.loads(request.content))
        return handler(request)

    llm = OpenAIResponsesClient(settings)
    llm._client = AsyncOpenAI(
        api_key="sk-test",
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(record)),
        max_retries=0,
    )
    return llm, bodies


CODE = "def LoadData():\n    pass\n"


async def test_agent_plans_calls_a_tool_and_answers(tmp_settings: Settings) -> None:
    replies = iter(
        [
            _response("resp_plan", [_message("Check naming\nWrite the review")]),
            _response(
                "resp_tool",
                [_function_call("detect_naming_issues", {"code": CODE, "language": "python"})],
            ),
            _response("resp_final", [_message("Rename LoadData to load_data.")]),
        ]
    )
    llm, bodies = _llm(tmp_settings, lambda r: httpx.Response(200, json=next(replies)))
    agent = AgentService(tmp_settings, llm, MemoryService(tmp_settings))

    result = await agent.run(
        AgentRequest(action=AgentAction.REVIEW, language=SupportedLanguage.PYTHON, code=CODE)
    )

    assert result.output == "Rename LoadData to load_data."
    assert [step.description for step in result.plan.steps] == ["Check naming", "Write the review"]
    assert [call.tool_name for call in result.tool_calls] == ["detect_naming_issues"]

    planning, first_turn, tool_turn = bodies
    assert "tools" not in planning
    assert {tool["name"] for tool in first_turn["tools"]} >= {"detect_naming_issues"}
    assert tool_turn["previous_response_id"] == "resp_tool"
    (tool_output,) = tool_turn["input"]
    assert tool_output["type"] == "function_call_output"
    assert tool_output["call_id"] == "call_1"
    assert json.loads(tool_output["output"])["issue_count"] == 1


async def test_api_error_becomes_llm_provider_error(tmp_settings: Settings) -> None:
    llm, _ = _llm(
        tmp_settings,
        lambda r: httpx.Response(
            401, json={"error": {"message": "Incorrect API key", "type": "invalid_request_error"}}
        ),
    )

    with pytest.raises(LLMProviderError, match="OpenAI API error"):
        await llm.create_response(instructions="x", input_items=[{"role": "user", "content": "hi"}])
