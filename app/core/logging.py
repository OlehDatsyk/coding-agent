"""Centralized logging configuration.

Provides a single `configure_logging` entry point so every module gets
consistent, readable log formatting instead of ad-hoc `print` statements.
"""

from __future__ import annotations

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging handlers and formatting.

    Idempotent: safe to call multiple times (e.g. in tests) without
    duplicating handlers.
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level.upper())

    # Avoid duplicate handlers if configure_logging() is called more than once.
    if any(isinstance(h, logging.StreamHandler) for h in root_logger.handlers):
        root_logger.handlers.clear()

    handler = logging.StreamHandler(stream=sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

    # Quiet down noisy third-party loggers unless we're in debug mode.
    for noisy_logger in ("httpx", "httpcore", "uvicorn.access"):
        logging.getLogger(noisy_logger).setLevel("WARNING")


def get_logger(name: str) -> logging.Logger:
    """Convenience wrapper around `logging.getLogger`."""
    return logging.getLogger(name)
