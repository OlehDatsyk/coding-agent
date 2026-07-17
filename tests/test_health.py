"""Tests for the /health endpoint."""

from __future__ import annotations

import os

from fastapi.testclient import TestClient


def test_health_check_returns_ok() -> None:
    os.environ.setdefault("OPENAI_API_KEY", "test-key-not-real")
    from app.main import app

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "app_name" in body
