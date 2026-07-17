"""Endpoint that runs the coding agent for any of its seven core actions."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import AgentServiceDep, HistoryServiceDep
from app.api.schemas import AgentRunRequest, AgentRunResponse
from app.core.exceptions import CodingAgentError, LLMProviderError
from app.core.logging import get_logger
from app.domain.models import AgentRequest

logger = get_logger(__name__)

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/run", response_model=AgentRunResponse)
async def run_agent(
    payload: AgentRunRequest,
    agent_service: AgentServiceDep,
    history_service: HistoryServiceDep,
) -> AgentRunResponse:
    session_id = payload.session_id or uuid.uuid4().hex

    domain_request = AgentRequest(
        action=payload.action,
        language=payload.language,
        code=payload.code,
        instructions=payload.instructions,
        session_id=session_id,
    )

    try:
        result = await agent_service.run(domain_request)
    except LLMProviderError as exc:
        logger.exception("LLM provider error while running agent")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    except CodingAgentError as exc:
        logger.exception("Agent execution error")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    history_service.record(result, input_code=payload.code, instructions=payload.instructions)

    return AgentRunResponse(
        session_id=result.session_id,
        action=result.action,
        language=result.language,
        plan=[p for p in result.plan.steps],
        tool_calls=[t for t in result.tool_calls],
        output=result.output,
        created_at=result.created_at,
    )
