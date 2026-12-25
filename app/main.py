"""FastAPI application entrypoint.

Run locally with:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import agent, health, history, prompts
from app.core.config import get_settings
from app.core.exceptions import CodingAgentError
from app.core.logging import configure_logging, get_logger

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings.ensure_directories()
    logger.info("Starting %s (env=%s, model=%s)", settings.app_name, settings.app_env, settings.openai_model)
    if not settings.openai_api_key:
        logger.warning(
            "OPENAI_API_KEY is not set. Agent endpoints will fail until it is "
            "configured in your .env file."
        )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="A modular, tool-using coding agent built with FastAPI and the OpenAI Responses API.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(CodingAgentError)
    async def coding_agent_error_handler(request: Request, exc: CodingAgentError) -> JSONResponse:
        logger.error("Unhandled application error on %s: %s", request.url.path, exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": exc.__class__.__name__, "detail": str(exc)},
        )

    app.include_router(health.router)
    app.include_router(agent.router)
    app.include_router(history.router)
    app.include_router(prompts.router)

    # Serve the built-in single-page dashboard/editor/history/prompt-library UI.
    app.mount("/", StaticFiles(directory="static", html=True), name="static")

    return app


app = create_app()
