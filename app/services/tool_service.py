"""Tools the agent can call via the OpenAI Responses API function-calling
mechanism.

Each tool is a small, deterministic, locally-executed Python function. The
agent decides *when* to call them; this module defines *what* they do and
exposes their JSON-schema definitions for the Responses API `tools`
parameter.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from app.core.exceptions import ToolExecutionError
from app.core.logging import get_logger
from app.domain.enums import SupportedLanguage

logger = get_logger(__name__)

# Naive per-language comment markers, used by the static analysis tool.
_LINE_COMMENT_MARKERS: dict[SupportedLanguage, str] = {
    SupportedLanguage.PYTHON: "#",
    SupportedLanguage.JAVASCRIPT: "//",
    SupportedLanguage.TYPESCRIPT: "//",
    SupportedLanguage.HTML: "<!--",
    SupportedLanguage.CSS: "/*",
}

_FUNCTION_PATTERNS: dict[SupportedLanguage, re.Pattern[str]] = {
    SupportedLanguage.PYTHON: re.compile(r"^\s*def\s+\w+\s*\("),
    SupportedLanguage.JAVASCRIPT: re.compile(r"function\s+\w+\s*\(|=>\s*{|=\s*function"),
    SupportedLanguage.TYPESCRIPT: re.compile(r"function\s+\w+\s*\(|=>\s*{|=\s*function"),
    SupportedLanguage.HTML: re.compile(r"<script"),
    SupportedLanguage.CSS: re.compile(r"[.#]?[\w-]+\s*{"),
}


def analyze_code_metrics(code: str, language: str) -> dict[str, Any]:
    """Compute lightweight static metrics for a code snippet.

    This is a deterministic heuristic analysis (no external linter
    dependency) covering line counts, comment ratio, and a rough function
    count. It gives the model concrete numbers to reason over instead of
    re-deriving them from the raw text.
    """
    try:
        lang = SupportedLanguage(language)
    except ValueError as exc:
        raise ToolExecutionError(f"Unsupported language for analysis: {language}") from exc

    lines = code.splitlines()
    total_lines = len(lines)
    blank_lines = sum(1 for line in lines if not line.strip())
    marker = _LINE_COMMENT_MARKERS[lang]
    comment_lines = sum(1 for line in lines if line.strip().startswith(marker))
    pattern = _FUNCTION_PATTERNS[lang]
    function_count = sum(1 for line in lines if pattern.search(line))
    longest_line = max((len(line) for line in lines), default=0)
    avg_line_length = round(sum(len(line) for line in lines) / total_lines, 2) if total_lines else 0.0

    return {
        "language": lang.value,
        "total_lines": total_lines,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines,
        "code_lines": total_lines - blank_lines - comment_lines,
        "approx_function_count": function_count,
        "longest_line_length": longest_line,
        "average_line_length": avg_line_length,
    }


def find_todo_comments(code: str) -> dict[str, Any]:
    """Scan a code snippet for TODO / FIXME / HACK markers with line numbers."""
    pattern = re.compile(r"(TODO|FIXME|HACK|XXX)[:\s](.*)", re.IGNORECASE)
    findings = []
    for line_no, line in enumerate(code.splitlines(), start=1):
        match = pattern.search(line)
        if match:
            findings.append(
                {
                    "line": line_no,
                    "marker": match.group(1).upper(),
                    "note": match.group(2).strip(),
                }
            )
    return {"count": len(findings), "findings": findings}


def detect_naming_issues(code: str, language: str) -> dict[str, Any]:
    """Flag common naming-convention issues for the given language.

    Python: expects snake_case function/variable names.
    JS/TS: expects camelCase function/variable names.
    """
    issues: list[str] = []
    try:
        lang = SupportedLanguage(language)
    except ValueError as exc:
        raise ToolExecutionError(f"Unsupported language for analysis: {language}") from exc

    if lang is SupportedLanguage.PYTHON:
        for match in re.finditer(r"def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", code):
            name = match.group(1)
            if name != name.lower() or "-" in name:
                issues.append(f"Function '{name}' does not follow snake_case convention.")
    elif lang in (SupportedLanguage.JAVASCRIPT, SupportedLanguage.TYPESCRIPT):
        for match in re.finditer(r"function\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*\(", code):
            name = match.group(1)
            if "_" in name or (name[:1].isupper() and not name.isupper()):
                issues.append(f"Function '{name}' does not follow camelCase convention.")

    return {"issue_count": len(issues), "issues": issues}


# --- Tool registry ---------------------------------------------------------

ToolFunction = Callable[..., dict[str, Any]]

TOOL_REGISTRY: dict[str, ToolFunction] = {
    "analyze_code_metrics": analyze_code_metrics,
    "find_todo_comments": find_todo_comments,
    "detect_naming_issues": detect_naming_issues,
}

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "name": "analyze_code_metrics",
        "description": (
            "Compute static metrics (line counts, comment ratio, approximate "
            "function count) for a code snippet. Use this before reviewing, "
            "refactoring, or explaining unfamiliar code."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The source code to analyze."},
                "language": {
                    "type": "string",
                    "enum": [lang.value for lang in SupportedLanguage],
                },
            },
            "required": ["code", "language"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "find_todo_comments",
        "description": "Scan code for TODO, FIXME, HACK, and XXX comment markers.",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The source code to scan."},
            },
            "required": ["code"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "detect_naming_issues",
        "description": (
            "Detect function-naming convention issues (snake_case for Python, "
            "camelCase for JavaScript/TypeScript)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The source code to inspect."},
                "language": {
                    "type": "string",
                    "enum": [lang.value for lang in SupportedLanguage],
                },
            },
            "required": ["code", "language"],
            "additionalProperties": False,
        },
    },
]


def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    """Look up and execute a registered tool by name, returning a JSON string."""
    import json

    if name not in TOOL_REGISTRY:
        raise ToolExecutionError(f"Unknown tool requested by model: {name}")
    try:
        result = TOOL_REGISTRY[name](**arguments)
    except TypeError as exc:
        raise ToolExecutionError(f"Invalid arguments for tool '{name}': {exc}") from exc
    logger.info("Executed tool '%s' with args=%s", name, arguments)
    return json.dumps(result)
