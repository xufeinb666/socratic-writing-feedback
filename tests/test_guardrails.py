"""Tests for structural helpers and the explicit answer-leak screen."""

from __future__ import annotations

import pytest

from socratic.demo import build_demo_report, get_demo_samples
from socratic.guardrails import (
    build_guardrail_report,
    find_excerpt_span,
    safe_rationale,
    safe_reflection,
    sanitize_hints,
    scan_text,
)


@pytest.mark.parametrize(
    "bad_hint",
    [
        "这里应该改成 decided。",
        "把 decide 改为 decided。",
        "正确形式是 decided。",
        "You should use 'decided' in this sentence.",
        "Replace decide with decided.",
        "The correct form is decided.",
        "Just add -ed to the verb.",
        "应该使用 decided 来表达过去。",
        "这里应该用 decided。",
    ],
)
def test_explicit_direct_corrections_are_flagged(bad_hint: str) -> None:
    assert scan_text(bad_hint), f"Expected direct-answer cue in: {bad_hint}"


@pytest.mark.parametrize(
    "good_hint",
    [
        "读一读 decide 所在的位置：这个决定发生在什么时候？哪一个动词形式能体现那个时间？",
        "在一般现在时中，he 后面的实义动词词形需要体现什么？先回忆规则，再对照原句。",
        "这里应该使用哪一种时态？先说出你的判断依据。",
        "What form should be used here? Which time reference in the sentence helps you decide?",
        "Which word class can modify the verb use? Compare it with the form you wrote.",
        "Read the sentence aloud and ask whether the two complete ideas need a clearer boundary.",
    ],
)
def test_socratic_questions_are_not_flagged(good_hint: str) -> None:
    assert not scan_text(good_hint), f"Unexpected false positive for: {good_hint}"


def test_sanitize_hints_replaces_only_flagged_level() -> None:
    hints = [
        "先看这一句，哪个词让你停顿？",
        "You should use 'went' instead of 'go'.",
        "试着朗读你的句子，并比较两个时间参照。",
    ]
    clean, findings = sanitize_hints(hints, feedback_language="中文（简体）", issue_index=2)
    assert len(clean) == 3
    assert clean[0] == hints[0]
    assert clean[2] == hints[2]
    assert clean[1] != hints[1]
    assert "went" not in clean[1]
    assert {finding.field for finding in findings} == {"I2.hint2"}
    report = build_guardrail_report(findings, withheld_count=1)
    assert not report.passed
    assert report.withheld_count == 1
    assert report.flagged_fields == ("I2.hint2",)


def test_english_fallbacks_are_english() -> None:
    clean, _ = sanitize_hints(
        ["Replace A with B.", "What do you notice?", "How could you test it?"],
        feedback_language="English",
        issue_index=1,
    )
    assert clean[0].startswith("Read the whole sentence")
    assert safe_rationale("English").startswith("This point deserves")
    assert safe_reflection(0, "English").startswith("Look back at your sentence")
    assert "因为" in safe_reflection(1, "中文（简体）")


def test_clean_hints_pass_with_no_withholding() -> None:
    clean, findings = sanitize_hints(
        ("What do you notice?", "Which rule applies?", "How could you test it?"),
        feedback_language="English",
        issue_index=1,
    )
    assert tuple(clean) == ("What do you notice?", "Which rule applies?", "How could you test it?")
    assert findings == []
    assert build_guardrail_report([], withheld_count=0).passed


def test_find_excerpt_span_exact_and_whitespace_tolerant() -> None:
    essay = "Last summer, I  decide to cook dinner.\n\nMy brother really eats everything."
    assert find_excerpt_span(essay, "I  decide") == (13, 22)
    span = find_excerpt_span(essay, "i decide   to cook")
    assert span is not None
    assert essay[span[0] : span[1]] == "I  decide to cook"
    assert find_excerpt_span(essay, "not in the essay") is None
    assert find_excerpt_span(essay, "  ") is None
    # Outer typographic quotes from a model are ignored.
    assert find_excerpt_span(essay, "“I  decide”") == (13, 22)


def test_all_curated_demo_feedback_passes_guard() -> None:
    for sample in get_demo_samples():
        report = build_demo_report(sample)
        assert report.guardrail.passed, (sample["id"], report.guardrail)
        assert report.guardrail.withheld_count == 0
