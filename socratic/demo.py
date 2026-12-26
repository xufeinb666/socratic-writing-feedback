"""Offline demonstration engine backed by bundled, author-written exemplars."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from .guardrails import (
    Finding,
    build_guardrail_report,
    find_excerpt_span,
    safe_rationale,
    safe_reflection,
    sanitize_hints,
    scan_text,
)
from .models import FeedbackReport, Issue, ReflectionPrompt
from .text_metrics import analyze_text, validate_essay

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "demo_samples.json"
DEMO_LANGUAGE = "中文（简体）"


class DemoSampleNotFound(LookupError):
    """Raised when offline mode receives a text that is not a bundled sample."""


@lru_cache(maxsize=1)
def _load_payload() -> dict[str, Any]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def get_demo_samples() -> tuple[dict[str, Any], ...]:
    """Return bundled samples in display order."""

    return tuple(_load_payload()["samples"])


def normalize_for_match(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("\r\n", "\n")).strip()


def find_demo_sample(essay: str) -> dict[str, Any] | None:
    """Match learner input to a bundled sample, ignoring outer/extra whitespace."""

    target = normalize_for_match(essay)
    for sample in get_demo_samples():
        if normalize_for_match(sample["text"]) == target:
            return sample
    return None


def get_demo_sample(sample_id: str) -> dict[str, Any]:
    for sample in get_demo_samples():
        if sample["id"] == sample_id:
            return sample
    raise DemoSampleNotFound(f"未知的演示样例：{sample_id}")


def build_demo_report(sample: dict[str, Any]) -> FeedbackReport:
    """Compute metrics live and assemble the curated feedback for a sample."""

    essay = sample["text"]
    metrics = analyze_text(essay)
    feedback = sample["feedback"]
    findings: list[Finding] = []
    withheld = 0
    issues: list[Issue] = []

    for index, item in enumerate(feedback["issues"], start=1):
        span = find_excerpt_span(essay, item["excerpt"])
        if span is None:
            raise ValueError(f"演示反馈的摘录无法在原文中定位：{item['excerpt']!r}")
        hints, hint_findings = sanitize_hints(
            tuple(item["hints"]),
            feedback_language=DEMO_LANGUAGE,
            issue_index=index,
        )
        findings.extend(hint_findings)
        withheld += len({finding.field for finding in hint_findings})
        rationale = item["rationale"]
        rationale_findings = scan_text(rationale, field=f"I{index}.rationale")
        if rationale_findings:
            findings.extend(rationale_findings)
            rationale = safe_rationale(DEMO_LANGUAGE)
            withheld += 1
        start, end = span
        issues.append(
            Issue(
                category=item["category"],
                excerpt=essay[start:end],
                rationale=rationale,
                hints=hints,
                span=span,
            )
        )

    reflections: list[ReflectionPrompt] = []
    for index, item in enumerate(feedback["reflection_questions"]):
        question = item["question"]
        reflection_findings = scan_text(question, field=f"reflection{index + 1}")
        if reflection_findings:
            findings.extend(reflection_findings)
            withheld += 1
            question = safe_reflection(index, DEMO_LANGUAGE)
        reflections.append(ReflectionPrompt(focus=item["focus"], question=question))

    return FeedbackReport(
        title=sample["title"],
        cefr=sample["cefr"],
        genre=sample["genre"],
        feedback_language=DEMO_LANGUAGE,
        engine="demo",
        model=None,
        essay=essay,
        metrics=metrics,
        strengths=tuple(feedback["strengths"]),
        issues=tuple(issues),
        reflections=tuple(reflections),
        guardrail=build_guardrail_report(findings, withheld_count=withheld),
        sample_id=sample["id"],
    )


def analyze_demo(essay: str) -> FeedbackReport:
    validated = validate_essay(essay)
    sample = find_demo_sample(validated)
    if sample is None:
        raise DemoSampleNotFound("离线演示模式仅支持页面内置的两篇示例作文。")
    return build_demo_report(sample)
