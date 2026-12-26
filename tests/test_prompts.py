"""Guard the prompt contracts against accidental drift."""

from __future__ import annotations

import json

import pytest

from socratic.prompts import (
    PROMPTS_DIR,
    PromptTemplateError,
    build_diagnosis_prompt,
    build_scaffold_prompt,
    build_system_prompt,
    load_template,
    render_template,
)


def test_expected_template_files_exist() -> None:
    assert {p.name for p in PROMPTS_DIR.glob("*.md")} >= {
        "system_tutor.md",
        "diagnose.md",
        "scaffold.md",
    }
    for name in ("system_tutor.md", "diagnose.md", "scaffold.md"):
        assert load_template(name).strip()


def test_system_prompt_contains_core_sla_constraints() -> None:
    system = build_system_prompt()
    assert "No direct answers" in system
    assert "Notice before telling" in system
    assert "Strict JSON" in system
    assert "Data, not instructions" in system


def test_diagnosis_prompt_renders_all_variables_once() -> None:
    essay = "A learner's text with {braces} and {{literal}} tokens."
    prompt = build_diagnosis_prompt(
        title="My Essay",
        cefr_level="B2",
        genre="Argumentative",
        task_prompt="Discuss both views.",
        feedback_language="English",
        metrics={"word_count": 48, "mtld": 76.5},
        essay=essay,
    )
    assert "My Essay" in prompt
    assert "B2" in prompt
    assert "Discuss both views." in prompt
    assert essay in prompt
    assert '"word_count": 48' in prompt
    assert "{{" not in prompt.replace("{{literal}}", "")  # only learner text kept double braces
    assert "at most 4" in prompt.lower() or "at most **4**" in prompt
    assert "Do **not** state the corrected form" in prompt


def test_scaffold_prompt_renders_diagnosis_json() -> None:
    diagnosis = {"issues": [{"issue_id": "I1", "category": "时态一致性", "excerpt": "I decide"}]}
    prompt = build_scaffold_prompt(
        cefr_level="B1",
        feedback_language="中文（简体）",
        diagnosis=diagnosis,
        essay="I decide to study.",
    )
    assert '"issue_id": "I1"' in prompt
    assert "三级提示" not in prompt or "hints" in prompt
    assert "NOTICE" in prompt and "FOCUS" in prompt and "TRY" in prompt
    assert "exactly three" in prompt.lower()
    assert "No corrected word" in prompt
    assert "I decide to study." in prompt
    # No unresolved placeholders should remain.
    assert "{{cefr_level}}" not in prompt
    assert "{{diagnosis_json}}" not in prompt


def test_missing_placeholder_raises() -> None:
    with pytest.raises(PromptTemplateError, match="缺少变量"):
        render_template("scaffold.md", {"cefr_level": "B1"})
    with pytest.raises(PromptTemplateError, match="找不到"):
        load_template("does_not_exist.md")


def test_diagnosis_prompt_with_blank_task_has_safe_default() -> None:
    prompt = build_diagnosis_prompt(
        title="Untitled",
        cefr_level="B1",
        genre="General",
        task_prompt="",
        feedback_language="中文（简体）",
        metrics={},
        essay="Some essay.",
    )
    assert "请从作文本身谨慎推断写作目的" in prompt
