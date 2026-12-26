"""Two-stage feedback pipeline for live LLM providers."""

from __future__ import annotations

from typing import Any, Protocol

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
from .prompts import build_diagnosis_prompt, build_scaffold_prompt, build_system_prompt
from .text_metrics import analyze_text

MAX_ISSUES = 4


class FeedbackEngineError(RuntimeError):
    """Raised when a model output cannot satisfy the pedagogical contract."""


class JSONLLM(Protocol):
    def complete_json(self, *, system_prompt: str, user_prompt: str) -> dict[str, Any]: ...


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


class FeedbackEngine:
    """Diagnose first, scaffold second; never let the LLM compute metrics."""

    def __init__(self, llm: JSONLLM, *, provider: str, model: str) -> None:
        self.llm = llm
        self.provider = provider
        self.model = model

    def analyze(
        self,
        essay: str,
        *,
        title: str = "",
        cefr_level: str = "B1",
        genre: str = "英语作文",
        task_prompt: str = "",
        feedback_language: str = "中文（简体）",
    ) -> FeedbackReport:
        cleaned = essay.strip()
        metrics = analyze_text(cleaned)
        system_prompt = build_system_prompt()

        diagnosis_prompt = build_diagnosis_prompt(
            title=title.strip() or "（未命名作文）",
            cefr_level=cefr_level,
            genre=genre,
            task_prompt=task_prompt.strip(),
            feedback_language=feedback_language,
            metrics=metrics.as_dict(),
            essay=cleaned,
        )
        raw_diagnosis = self.llm.complete_json(
            system_prompt=system_prompt, user_prompt=diagnosis_prompt
        )
        diagnosis = self._validate_diagnosis(raw_diagnosis, cleaned)

        scaffold_prompt = build_scaffold_prompt(
            cefr_level=cefr_level,
            feedback_language=feedback_language,
            diagnosis={
                "title": diagnosis["title"],
                "strengths": diagnosis["strengths"],
                "issues": [
                    {
                        "issue_id": item["id"],
                        "category": item["category"],
                        "excerpt": item["excerpt"],
                        "rationale": item["rationale"],
                    }
                    for item in diagnosis["issues"]
                ],
            },
            essay=cleaned,
        )
        raw_scaffold = self.llm.complete_json(
            system_prompt=system_prompt, user_prompt=scaffold_prompt
        )
        return self._assemble(
            raw_scaffold=raw_scaffold,
            essay=cleaned,
            metrics=metrics,
            diagnosis=diagnosis,
            title=title.strip(),
            cefr_level=cefr_level,
            genre=genre,
            feedback_language=feedback_language,
        )

    @staticmethod
    def _validate_diagnosis(raw: dict[str, Any], essay: str) -> dict[str, Any]:
        raw_strengths = raw.get("strengths")
        strengths: list[str] = []
        if isinstance(raw_strengths, list):
            strengths = [_text(item) for item in raw_strengths if _text(item)]
        if not strengths:
            strengths = ["你已经完成了完整的表意尝试；接下来由你决定把哪一处作为修改起点。"]
        strengths = strengths[:3]

        raw_issues = raw.get("issues")
        if not isinstance(raw_issues, list):
            raise FeedbackEngineError("AI 返回的诊断缺少问题列表，请重试。")
        issues: list[dict[str, Any]] = []
        occupied: list[tuple[int, int]] = []
        for item in raw_issues:
            if not isinstance(item, dict):
                continue
            category = _text(item.get("category"))
            rationale = _text(item.get("rationale"))
            excerpt_raw = _text(item.get("excerpt"))
            span = find_excerpt_span(essay, excerpt_raw)
            if not category or not rationale or span is None:
                continue
            start, end = span
            # Keep highlighting unambiguous: no repeated spans or overlapping marks.
            if any(start < old_end and end > old_start for old_start, old_end in occupied):
                continue
            occupied.append((start, end))
            issues.append(
                {
                    "id": f"I{len(issues) + 1}",
                    "category": category[:60],
                    "excerpt": essay[start:end],
                    "rationale": rationale,
                    "span": (start, end),
                }
            )
            if len(issues) >= MAX_ISSUES:
                break
        if not issues:
            raise FeedbackEngineError(
                "模型没有给出能在原文中准确定位的反馈。请重试一次；若仍失败，可改用离线演示样例。"
            )
        return {
            "title": _text(raw.get("title")) or "我的作文",
            "strengths": strengths,
            "issues": issues,
        }

    def _assemble(
        self,
        *,
        raw_scaffold: dict[str, Any],
        essay: str,
        metrics: Any,
        diagnosis: dict[str, Any],
        title: str,
        cefr_level: str,
        genre: str,
        feedback_language: str,
    ) -> FeedbackReport:
        raw_scaffolds = raw_scaffold.get("scaffolds")
        if not isinstance(raw_scaffolds, list):
            raise FeedbackEngineError("AI 返回的提示缺少 scaffolds 列表，请重试。")
        by_id: dict[str, dict[str, Any]] = {}
        for entry in raw_scaffolds:
            if isinstance(entry, dict) and isinstance(entry.get("issue_id"), str):
                by_id[entry["issue_id"].strip()] = entry

        findings: list[Finding] = []
        withheld = 0
        issues: list[Issue] = []
        for index, item in enumerate(diagnosis["issues"], start=1):
            entry = by_id.get(item["id"])
            if entry is None:
                raise FeedbackEngineError(f"AI 返回的提示缺少 {item['id']} 的对应内容，请重试。")
            raw_hints = entry.get("hints")
            if (
                not isinstance(raw_hints, list)
                or len(raw_hints) != 3
                or any(not _text(hint) for hint in raw_hints)
            ):
                raise FeedbackEngineError(f"{item['id']} 的三级提示格式不完整，请重试。")
            hints, hint_findings = sanitize_hints(
                [str(hint) for hint in raw_hints],
                feedback_language=feedback_language,
                issue_index=index,
            )
            findings.extend(hint_findings)
            withheld += len({finding.field for finding in hint_findings})

            rationale = item["rationale"]
            rationale_findings = scan_text(rationale, field=f"I{index}.rationale")
            if rationale_findings:
                findings.extend(rationale_findings)
                rationale = safe_rationale(feedback_language)
                withheld += 1
            issues.append(
                Issue(
                    category=item["category"],
                    excerpt=item["excerpt"],
                    rationale=rationale,
                    hints=hints,
                    span=item["span"],
                )
            )

        raw_reflections = raw_scaffold.get("reflection_questions")
        reflections: list[ReflectionPrompt] = []
        if isinstance(raw_reflections, list):
            for entry in raw_reflections:
                if not isinstance(entry, dict):
                    continue
                question = _text(entry.get("question"))
                focus = _text(entry.get("focus"))
                if question and focus:
                    reflections.append(ReflectionPrompt(focus=focus[:40], question=question))
        if len(reflections) < 3:
            raise FeedbackEngineError("AI 返回的引导性反思问题不足三个，请重试。")
        reflections = reflections[:3]
        safe_reflections: list[ReflectionPrompt] = []
        for index, reflection in enumerate(reflections):
            reflected_findings = scan_text(reflection.question, field=f"reflection{index + 1}")
            if reflected_findings:
                findings.extend(reflected_findings)
                withheld += 1
                question = safe_reflection(index, feedback_language)
            else:
                question = reflection.question
            safe_reflections.append(ReflectionPrompt(focus=reflection.focus, question=question))

        report = build_guardrail_report(findings, withheld_count=withheld)
        return FeedbackReport(
            title=title or diagnosis["title"],
            cefr=cefr_level,
            genre=genre,
            feedback_language=feedback_language,
            engine=self.provider,
            model=self.model,
            essay=essay,
            metrics=metrics,
            strengths=tuple(diagnosis["strengths"]),
            issues=tuple(issues),
            reflections=tuple(safe_reflections),
            guardrail=report,
        )
