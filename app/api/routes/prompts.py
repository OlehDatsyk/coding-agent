"""Endpoints for the reusable Prompt Library."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.api.deps import PromptLibraryServiceDep
from app.api.schemas import PromptTemplateCreateRequest, PromptTemplateResponse
from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.domain.models import PromptTemplate

logger = get_logger(__name__)

router = APIRouter(prefix="/api/prompts", tags=["prompts"])


@router.get("", response_model=list[PromptTemplateResponse])
async def list_prompts(prompt_library: PromptLibraryServiceDep) -> list[PromptTemplateResponse]:
    templates = prompt_library.list_all()
    return [PromptTemplateResponse.model_validate(t.model_dump(mode="json")) for t in templates]


@router.post("", response_model=PromptTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_prompt(
    payload: PromptTemplateCreateRequest, prompt_library: PromptLibraryServiceDep
) -> PromptTemplateResponse:
    template = PromptTemplate(
        title=payload.title,
        action=payload.action,
        language=payload.language,
        template=payload.template,
        tags=payload.tags,
    )
    created = prompt_library.create(template)
    return PromptTemplateResponse.model_validate(created.model_dump(mode="json"))


@router.get("/{prompt_id}", response_model=PromptTemplateResponse)
async def get_prompt(prompt_id: str, prompt_library: PromptLibraryServiceDep) -> PromptTemplateResponse:
    try:
        template = prompt_library.get(prompt_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return PromptTemplateResponse.model_validate(template.model_dump(mode="json"))


@router.delete("/{prompt_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_prompt(prompt_id: str, prompt_library: PromptLibraryServiceDep) -> None:
    prompt_library.delete(prompt_id)
