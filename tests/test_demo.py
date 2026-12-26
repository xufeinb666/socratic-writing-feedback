"""Tests for the bundled offline demonstration engine and export."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from socratic.demo import (
    DATA_PATH,
    DemoSampleNotFound,
    analyze_demo,
    build_demo_report,
    find_demo_sample,
    get_demo_sample,
    get_demo_samples,
)
from socratic.export import report_to_markdown
from socratic.text_metrics import EssayValidationError, analyze_text


def test_demo_dataset_is_explicitly_synthetic_and_complete() -> None:
    raw = json.loads(Path(DATA_PATH).read_text(encoding="utf-8"))
    assert "not real student data" in raw["description"].lower()
    samples = get_demo_samples()
    assert [s["id"] for s in samples] == ["narrative_b1", "argument_b2"]
    for sample in samples:
        assert sample["cefr"] in {"B1", "B2"}
        assert len(sample["feedback"]["issues"]) == 4
        assert len(sample["feedback"]["strengths"]) >= 2
        assert len(sample["feedback"]["reflection_questions"]) == 3
        for issue in sample["feedback"]["issues"]:
            assert len(issue["hints"]) == 3
            assert all(hint.strip() for hint in issue["hints"])
            assert issue["excerpt"] in sample["text"]
        assert sample["text"] not in {"", " "}


def test_each_demo_report_recomputes_metrics_and_preserves_spans() -> None:
    for sample in get_demo_samples():
        report = build_demo_report(sample)
        assert report.engine == "demo"
        assert report.sample_id == sample["id"]
        assert report.metrics == analyze_text(sample["text"])
        assert len(report.issues) == 4
        assert len(report.reflections) == 3
        for index, issue in enumerate(report.issues, start=1):
            assert issue.span is not None
            start, end = issue.span
            assert report.essay[start:end] == issue.excerpt
            assert len(issue.hints) == 3
            assert issue.category and issue.rationale
            assert issue.category in report.as_dict()["issues"][index - 1]["category"]
        assert report.engine_label == "内置示例 · 离线演示"


def test_demo_matching_ignores_whitespace_differences() -> None:
    sample = get_demo_sample("argument_b2")
    slightly_reformatted = sample["text"].replace("\n\n", "\n \n") + "\n\n"
    assert find_demo_sample(slightly_reformatted)["id"] == "argument_b2"
    assert analyze_demo(slightly_reformatted).title == sample["title"]


def test_demo_mode_reports_validation_before_custom_text_notice() -> None:
    with pytest.raises(EssayValidationError):
        analyze_demo("Too short.")
    custom = (
        "My hometown is a small city near the sea. Every summer many visitors come to the beach. "
        "They enjoy seafood and watch the beautiful sunset. I love my hometown very much."
    )
    with pytest.raises(DemoSampleNotFound):
        analyze_demo(custom)


def test_corrected_target_forms_do_not_leak_into_flagship_feedback() -> None:
    report = build_demo_report(get_demo_sample("narrative_b1"))
    visible = " ".join(
        [item.rationale for item in report.issues]
        + [hint for issue in report.issues for hint in issue.hints]
        + [prompt.question for prompt in report.reflections]
        + list(report.strengths)
    )
    for corrected in ("decided", "bored", "eats", "semicolon"):
        assert not re.search(rf"\b{corrected}\b", visible, flags=re.I)
    # Each rung is a distinct piece of scaffolding rather than a repeated sentence.
    for issue in report.issues:
        assert len(set(issue.hints)) == 3


def test_b2_feedback_never_contains_rewritten_sentences() -> None:
    report = build_demo_report(get_demo_sample("argument_b2"))
    visible = " ".join(
        [item.rationale for item in report.issues]
        + [hint for issue in report.issues for hint in issue.hints]
        + [prompt.question for prompt in report.reflections]
    )
    # The erroneous forms can be named for noticing, but the corrected local
    # phrases must not be supplied as model answers.
    for corrected_phrase in (
        "few of them really know",
        "will become wider",
        "algorithms may discriminate",
        "use it responsibly",
    ):
        assert not re.search(rf"(?<!\w){re.escape(corrected_phrase)}(?!\w)", visible, flags=re.I)


def test_report_to_markdown_includes_student_record_and_unlocked_levels() -> None:
    report = build_demo_report(get_demo_sample("narrative_b1"))
    markdown = report_to_markdown(
        report,
        note="我发现自己把时间状语和动词形式分开检查了。",
        attempt="I was very nervous because I cut my finger while chopping onions.",
        unlocked=[3, 2, 1, 1],
    )
    assert "# Socratic Writing Feedback · 学习记录" in markdown
    assert "The Day I Learned to Cook for My Family" in markdown
    assert "| 词数 | 192 |" in markdown
    assert "| MTLD（词汇多样性） | 116.2 |" in markdown
    assert "我使用的提示层级：3 / 3" in markdown
    assert "我使用的提示层级：2 / 3" in markdown
    assert "L3 · 尝试 Try" in markdown
    assert "我发现自己把时间状语和动词形式分开检查了。" in markdown
    assert "because I cut my finger" in markdown
    assert "sk-" not in markdown
    assert report.issues[1].hints[2] not in markdown  # level 3 not yet unlocked for I2


def test_report_to_markdown_handles_empty_student_fields() -> None:
    report = build_demo_report(get_demo_sample("argument_b2"))
    markdown = report_to_markdown(report)
    assert "尚未填写" in markdown
    assert report.title in markdown


def test_unknown_sample_id() -> None:
    with pytest.raises(DemoSampleNotFound):
        get_demo_sample("not_a_sample")
