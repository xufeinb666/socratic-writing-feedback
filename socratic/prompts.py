"""Prompt-template loading and safe placeholder rendering."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
_PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


class PromptTemplateError(ValueError):
    """Raised when a template is missing or a placeholder cannot be filled."""


def load_template(name: str) -> str:
    """Load a UTF-8 prompt template from the repository's ``prompts`` folder."""

    path = PROMPTS_DIR / name
    if not path.is_file():
        raise PromptTemplateError(f"找不到提示词模板：{name}")
    return path.read_text(encoding="utf-8")


def render_template(name: str, values: dict[str, Any]) -> str:
    """Replace ``{{key}}`` placeholders with supplied values.

    Single-brace JSON examples in the templates are untouched.  Replacement is
    single-pass, so text inside a learner's essay is never interpreted as a
    template placeholder.
    """

    template = load_template(name)
    missing: set[str] = set()

    def substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            missing.add(key)
            return match.group(0)
        value = values[key]
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False, indent=2)
        return str(value)

    rendered = _PLACEHOLDER.sub(substitute, template)
    if missing:
        raise PromptTemplateError(f"模板 {name} 缺少变量：{', '.join(sorted(missing))}")
    return rendered


def build_diagnosis_prompt(
    *,
    title: str,
    cefr_level: str,
    genre: str,
    task_prompt: str,
    feedback_language: str,
    metrics: dict[str, Any],
    essay: str,
) -> str:
    return render_template(
        "diagnose.md",
        {
            "title": title,
            "cefr_level": cefr_level,
            "genre": genre,
            "task_prompt": task_prompt or "（未提供；请从作文本身谨慎推断写作目的）",
            "feedback_language": feedback_language,
            "metrics_json": metrics,
            "essay": essay,
        },
    )


def build_scaffold_prompt(
    *,
    cefr_level: str,
    feedback_language: str,
    diagnosis: dict[str, Any],
    essay: str,
) -> str:
    return render_template(
        "scaffold.md",
        {
            "cefr_level": cefr_level,
            "feedback_language": feedback_language,
            "diagnosis_json": diagnosis,
            "essay": essay,
        },
    )


def build_system_prompt() -> str:
    return load_template("system_tutor.md")
