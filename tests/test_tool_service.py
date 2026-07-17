"""Tests for local, deterministic agent tools."""

from __future__ import annotations

import json

from app.services.tool_service import (
    analyze_code_metrics,
    detect_naming_issues,
    execute_tool,
    find_todo_comments,
)


def test_analyze_code_metrics_counts_lines_and_functions() -> None:
    code = "def foo():\n    # a comment\n    return 1\n\ndef bar():\n    return 2\n"
    result = analyze_code_metrics(code, "python")

    assert result["total_lines"] == 6
    assert result["blank_lines"] == 1
    assert result["comment_lines"] == 1
    assert result["approx_function_count"] == 2


def test_find_todo_comments_detects_markers() -> None:
    code = "x = 1\n# TODO: fix this later\ny = 2\n# FIXME broken\n"
    result = find_todo_comments(code)

    assert result["count"] == 2
    markers = {f["marker"] for f in result["findings"]}
    assert markers == {"TODO", "FIXME"}


def test_detect_naming_issues_flags_non_snake_case_python() -> None:
    code = "def MyFunction():\n    pass\n\ndef good_name():\n    pass\n"
    result = detect_naming_issues(code, "python")

    assert result["issue_count"] == 1
    assert "MyFunction" in result["issues"][0]


def test_execute_tool_returns_json_string() -> None:
    raw = execute_tool("find_todo_comments", {"code": "# TODO: x"})
    parsed = json.loads(raw)
    assert parsed["count"] == 1
