"""Endpoints for browsing and managing past agent runs (the History tab)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import HistoryServiceDep
from app.api.schemas import HistoryEntryResponse
from app.core.exceptions import NotFoundError
from app.core.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[HistoryEntryResponse])
async def list_history(
    history_service: HistoryServiceDep,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[HistoryEntryResponse]:
    entries = history_service.list_entries(limit=limit)
    return [HistoryEntryResponse.model_validate(e.model_dump(mode="json")) for e in entries]


@router.get("/{entry_id}", response_model=HistoryEntryResponse)
async def get_history_entry(entry_id: str, history_service: HistoryServiceDep) -> HistoryEntryResponse:
    try:
        entry = history_service.get_entry(entry_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return HistoryEntryResponse.model_validate(entry.model_dump(mode="json"))


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_history_entry(entry_id: str, history_service: HistoryServiceDep) -> None:
    history_service.delete_entry(entry_id)
