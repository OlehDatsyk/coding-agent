"""The AgentService orchestrates a single agent run end to end:

1. Planning   - ask the model for a short step-by-step plan before acting.
2. Memory     - inject recent session context so multi-turn requests stay coherent.
3. Tool Calling - run a bounded loop, letting the model call local tools
                  (static analysis, TODO scanning, naming checks) and feeding
                  results back until it produces a final answer.
4. Reasoning  - delegated to the OpenAI Responses API's `reasoning.effort`
                  parameter for reasoning-capable models (see openai_client).

This is the only place in the codebase that ties the domain, tools, and the
LLM client together, keeping the API layer a thin translation shim.
"""

from __future__ import annotations

from typing import Any

from app.core.config import Settings
from app.core.exceptions import LLMProviderError
from app.core.logging import get_logger
from app.domain.enums import AgentAction, MessageRole, PlanStepStatus
from app.domain.models import AgentRequest, AgentResult, ExecutionPlan, PlanStep, ToolCallRecord
from app.services.memory_service import MemoryService
from app.services.openai_client import OpenAIResponsesClient
from app.services.tool_service import TOOL_DEFINITIONS, execute_tool

logger = get_logger(__name__)

_ACTION_INSTRUCTIONS: dict[AgentAction, str] = {
    AgentAction.EXPLAIN: (
        "You explain code clearly and precisely for the developer's stated "
        "skill level. Cover what the code does, why it's structured that "
        "way, and call out any non-obvious behavior."
    ),
    AgentAction.REVIEW: (
        "You perform a thorough code review. Identify bugs, edge cases, "
        "security issues, performance concerns, and readability problems. "
        "Structure findings by severity (critical, warning, suggestion)."
    ),
    AgentAction.REFACTOR: (
        "You refactor code to improve structure, readability, and "
        "maintainability WITHOUT changing external behavior. Always return "
        "the complete refactored code, followed by a short list of the "
        "changes you made and why."
    ),
    AgentAction.GENERATE: (
        "You write complete, production-quality code that fulfills the "
        "user's instructions exactly. Include necessary imports and handle "
        "obvious edge cases. Do not include placeholders like 'TODO' or "
        "'implement this later'."
    ),
    AgentAction.DEBUG: (
        "You diagnose and fix bugs. Identify the root cause first, then "
        "provide the corrected code in full, then briefly explain the fix."
    ),
    AgentAction.WRITE_TESTS: (
        "You write thorough automated tests for the given code, covering "
        "typical cases, edge cases, and failure/error cases. Use the "
        "idiomatic test framework for the language (pytest for Python, "
        "Jest for JavaScript/TypeScript)."
    ),
    AgentAction.GENERATE_DOCS: (
        "You write clear developer documentation for the given code: a "
        "summary, parameter/return descriptions, and usage examples, "
        "formatted in Markdown."
    ),
}


class AgentService:
    """Coordinates planning, memory, tool calling, and LLM calls for a request."""

    def __init__(
        self,
        settings: Settings,
        llm_client: OpenAIResponsesClient,
        memory_service: MemoryService,
    ) -> None:
        self._settings = settings
        self._llm = llm_client
        self._memory = memory_service

    async def run(self, request: AgentRequest) -> AgentResult:
        plan = await self._build_plan(request)
        memory_context = self._memory.as_prompt_context(request.session_id)

        instructions = self._build_instructions(request, plan, memory_context)
        input_items: list[dict[str, Any]] = [
            {
                "role": "user",
                "content": self._build_user_content(request),
            }
        ]

        tool_calls_made: list[ToolCallRecord] = []
        final_text = await self._run_tool_loop(instructions, input_items, tool_calls_made)

        for step in plan.steps:
            step.status = PlanStepStatus.COMPLETED

        self._memory.append_message(
            request.session_id, MessageRole.USER, request.instructions or request.code[:500]
        )
        self._memory.append_message(request.session_id, MessageRole.ASSISTANT, final_text[:2000])

        return AgentResult(
            session_id=request.session_id,
            action=request.action,
            language=request.language,
            plan=plan,
            tool_calls=tool_calls_made,
            output=final_text,
        )

    async def _build_plan(self, request: AgentRequest) -> ExecutionPlan:
        """Ask the model for a short, numbered plan before doing the real work.

        This is a lightweight planning pass: a small, fast call that produces
        3-5 short step descriptions, giving the agent (and the UI) visibility
        into its own approach before the heavier tool-calling pass runs.
        """
        goal = f"{request.action.value} ({request.language.value} code)"
        planning_instructions = (
            "You are a planning assistant for a coding agent. Given the task "
            "below, respond with 3 to 5 short imperative steps (max 12 words "
            "each), one per line, no numbering, no extra commentary."
        )
        user_prompt = (
            f"Task: {request.action.value}\n"
            f"Language: {request.language.value}\n"
            f"Instructions: {request.instructions or '(none provided)'}\n"
            f"Code length: {len(request.code)} characters"
        )
        try:
            response = await self._llm.create_response(
                instructions=planning_instructions,
                input_items=[{"role": "user", "content": user_prompt}],
            )
            raw_text = self._llm.extract_output_text(response)
        except LLMProviderError:
            logger.warning("Planning pass failed; falling back to a single generic step")
            raw_text = ""

        step_lines = [line.strip("-* \t") for line in raw_text.splitlines() if line.strip()]
        if not step_lines:
            step_lines = [
                f"Analyze the provided {request.language.value} code and {request.action.value} it."
            ]

        steps = [PlanStep(description=line) for line in step_lines[:5]]
        return ExecutionPlan(goal=goal, steps=steps)

    def _build_instructions(self, request: AgentRequest, plan: ExecutionPlan, memory_context: str) -> str:
        base = _ACTION_INSTRUCTIONS[request.action]
        plan_text = "\n".join(f"- {s.description}" for s in plan.steps)
        parts = [
            base,
            "You may call the available tools if they would help you produce a "
            "more accurate answer. Only call a tool when it materially helps.",
            f"Your plan for this task:\n{plan_text}",
        ]
        if memory_context:
            parts.append(memory_context)
        return "\n\n".join(parts)

    @staticmethod
    def _build_user_content(request: AgentRequest) -> str:
        sections = [f"Language: {request.language.value}"]
        if request.instructions:
            sections.append(f"Instructions: {request.instructions}")
        if request.code:
            sections.append(f"Code:\n```{request.language.value}\n{request.code}\n```")
        return "\n\n".join(sections)

    async def _run_tool_loop(
        self,
        instructions: str,
        input_items: list[dict[str, Any]],
        tool_calls_made: list[ToolCallRecord],
    ) -> str:
        """Run the bounded plan -> call -> tool -> call loop until completion."""
        previous_response_id: str | None = None
        current_input = input_items

        for iteration in range(self._settings.max_tool_call_iterations):
            response = await self._llm.create_response(
                instructions=instructions,
                input_items=current_input,
                tools=TOOL_DEFINITIONS,
                previous_response_id=previous_response_id,
            )
            previous_response_id = getattr(response, "id", None)
            function_calls = self._llm.extract_function_calls(response)

            if not function_calls:
                return self._llm.extract_output_text(response)

            logger.info("Iteration %d: model requested %d tool call(s)", iteration, len(function_calls))
            tool_outputs: list[dict[str, Any]] = []
            for call in function_calls:
                try:
                    result_str = execute_tool(call["name"], call["arguments"])
                except Exception as exc:  # noqa: BLE001 - surface tool errors to the model
                    logger.warning("Tool '%s' failed: %s", call["name"], exc)
                    result_str = f'{{"error": "{exc}"}}'

                tool_calls_made.append(
                    ToolCallRecord(tool_name=call["name"], arguments=call["arguments"], result=result_str)
                )
                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": call["call_id"],
                        "output": result_str,
                    }
                )

            # Next turn only needs the new tool outputs; `previous_response_id`
            # carries the rest of the conversation state for us.
            current_input = tool_outputs

        logger.warning("Tool-call loop reached max iterations without a final answer")
        return (
            "The agent reached the maximum number of tool-call iterations "
            "without producing a final answer. Please try a smaller request."
        )
