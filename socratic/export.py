"""Markdown learning-record export for a feedback session."""

from __future__ import annotations

from .models import FeedbackReport

LEVEL_LABELS = ("L1 · 定位 Notice", "L2 · 聚焦 Focus", "L3 · 尝试 Try")


def report_to_markdown(
    report: FeedbackReport,
    *,
    note: str = "",
    attempt: str = "",
    unlocked: list[int] | None = None,
) -> str:
    """Export the learner's own record (no API key or hidden reasoning included)."""

    m = report.metrics
    lines = [
        f"# Socratic Writing Feedback · 学习记录",
        "",
        f"- 作文：{report.title}",
        f"- 自评参照：{report.cefr} · {report.genre}",
        f"- 反馈来源：{report.engine_label}",
        f"- 反馈语言：{report.feedback_language}",
        "",
        "## 1 · 语言档案（本地计算，仅供描述）",
        "",
        "| 指标 | 数值 |",
        "|---|---:|",
        f"| 词数 | {m.word_count} |",
        f"| 句数 | {m.sentence_count} |",
        f"| 平均句长（词/句） | {m.mean_sentence_length} |",
        f"| ≥25 词长句占比 | {m.long_sentence_ratio * 100:.1f}% |",
        f"| 句长标准差 | {m.sentence_length_sd} |",
        f"| MTLD（词汇多样性） | {m.mtld} |",
        f"| MATTR-50 | {m.mattr} |",
        f"| Flesch Reading Ease | {m.flesch_reading_ease} |",
        f"| Flesch–Kincaid Grade | {m.flesch_kincaid_grade} |",
        "",
        "> 指标是描述性透镜，不是分数，也不用于高利害评价。",
        "",
        "## 2 · 你已经做得很好的地方",
        "",
    ]
    lines.extend(f"- {strength}" for strength in report.strengths)
    lines.extend(["", "## 3 · 值得注意的地方与我的提示使用", ""])

    for index, issue in enumerate(report.issues):
        used = (unlocked[index] if unlocked and index < len(unlocked) else 1)
        lines.extend(
            [
                f"### 注意点 {index + 1} · {issue.category}",
                "",
                f"> {issue.excerpt}",
                "",
                issue.rationale,
                "",
                f"我使用的提示层级：{min(max(used, 1), 3)} / 3",
                "",
            ]
        )
        for level in range(min(max(used, 1), 3)):
            lines.append(f"- **{LEVEL_LABELS[level]}**：{issue.hints[level]}")
        lines.append("")

    lines.extend(["## 4 · 引导性反思问题", ""])
    for index, reflection in enumerate(report.reflections, start=1):
        lines.extend([f"### {index}. {reflection.focus}", "", reflection.question, ""])

    lines.extend(["## 5 · 我的修改尝试（学生原创）", ""])
    lines.append(attempt.strip() if attempt.strip() else "_（尚未填写）_")
    lines.extend(["", "## 6 · 我的反思笔记", ""])
    lines.append(note.strip() if note.strip() else "_（尚未填写）_")
    lines.extend(
        [
            "",
            "---",
            "本记录由 Socratic Writing Feedback 生成。AI 只提供提示与问题，未提供参考范文或直接答案。",
            "",
        ]
    )
    return "\n".join(lines)
