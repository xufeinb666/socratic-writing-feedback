"""Deterministic safeguards for a "hints, not answers" tutoring contract.

The guard is intentionally conservative and layered on top of prompt design and
structural validation.  It detects explicit correction moves in generated text.
No finite pattern list can prove semantic non-leakage; the report therefore
describes this as rule-based screening, not as a guarantee.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import GuardrailReport

_DIRECT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    # --- Chinese: explicit replacement / answer-giving moves ---
    ("zh_replace", re.compile(r"(?:改为|改成|换成|改写为|替换为|替换成)")),
    (
        "zh_should_replace",
        re.compile(r"(?:应|应该|应当|需要|可以|不妨|建议|最好|必须).{0,8}(?:改|换|替换|删去|删除|去掉|加上|添加|插入|补上)"),
    ),
    (
        "zh_answer_is",
        re.compile(r"(?:正确|标准|恰当|地道|合适|规范)(?:的)?(?:形式|说法|表达|答案|写法|用词|拼写)(?:是|为|应为|应该是|应是)"),
    ),
    (
        "zh_use_target",
        re.compile(r"(?:应|应该|应当|需要|必须|直接|只需|只要|不妨|建议|最好).{0,6}(?:使用|采用|写成|写作|拼作|填|用)\s*[“\"'‘]?[A-Za-z]"),
    ),
    ("zh_should_be", re.compile(r"(?:应该|应|应当|必须|需要)是\s*[“\"'‘]?[A-Za-z]")),
    # --- English: explicit replacement / answer-giving moves ---
    ("en_replace", re.compile(r"\b(?:change|replace|swap|rewrite|edit|correct)\b.{0,48}\b(?:to|with|as|into)\b", re.I)),
    (
        "en_correct_version",
        re.compile(r"\b(?:correct(?:ed)?|revised|fixed|right|model)\s+(?:version|sentence|form|answer|way|wording|phrase)\s+(?:is|would be|should be|reads)\b", re.I),
    ),
    (
        "en_answer_is",
        re.compile(r"\bthe\s+(?:correct\s+|right\s+|standard\s+)?(?:answer|form|word|phrase|version|spelling)\s+(?:is|should be|would be)\b", re.I),
    ),
    (
        "en_directive",
        re.compile(r"\byou\s+(?:should|must|need\s+to|have\s+to|ought\s+to|can\s+simply)\s+(?:use|write|say|add|remove|drop|delete|change|replace|choose|put|insert|omit|spell|form|conjugate)\b", re.I),
    ),
    ("en_just_do", re.compile(r"\b(?:simply|just)\s+(?:use|write|say|add|change|replace|delete|drop|remove|insert|omit)\b", re.I)),
    (
        "en_quoted_instead",
        re.compile(r"\b(?:say|write|use)\s+[\"“'‘][^\"”'’]{1,60}[\"”'’]\s+(?:instead|here|there)\b", re.I),
    ),
    (
        "en_instead_of",
        re.compile(r"\binstead\s+of\s+[\"“'‘]?[^,.;]{1,48},\s*(?:use|write|say|choose)\b", re.I),
    ),
    (
        "en_add_token",
        re.compile(r"\b(?:add|insert|attach|append)\s+(?:a[n]?\s+|the\s+)?(?:-[a-z]+|suffix|ending|letter|comma|semicolon|conjunction|article)\b", re.I),
    ),
    (
        "en_delete_token",
        re.compile(r"\b(?:delete|remove|drop|omit)\s+(?:the\s+)?(?:word\s+|comma\s+|article\s+)?[\"“'‘]", re.I),
    ),
)


@dataclass(frozen=True)
class Finding:
    field: str
    pattern: str
    matched_text: str


def scan_text(text: str, *, field: str = "text") -> list[Finding]:
    """Return explicit correction cues found in ``text``."""

    findings: list[Finding] = []
    for name, pattern in _DIRECT_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(Finding(field=field, pattern=name, matched_text=match.group(0)))
    return findings


def _safe_fallback(level: int, feedback_language: str) -> str:
    zh = (
        "回到原文这一处，慢慢重读整句：哪个词或结构让你停顿？你原本想表达什么？先只描述你观察到的现象。",
        "围绕这一处，你需要调用的是哪一条语言规则？先用自己的话回忆规则，再比较原句的形式是否符合它。",
        "先说出你原本想表达的意思，再尝试一个最小的自主修改；改完后重读整句，向自己解释为什么这样更清楚。",
    )
    en = (
        "Read the whole sentence slowly. Which word or structure makes you pause, and what did you intend to express? First describe what you notice.",
        "Which language rule is relevant here? Try to recall it in your own words, then compare it with the form in your sentence.",
        "State what you wanted to express, try one small self-authored revision, then reread the sentence and explain why it is clearer.",
    )
    bank = en if feedback_language.strip().lower().startswith("en") else zh
    return bank[max(1, min(3, level)) - 1]


def sanitize_hints(
    hints: list[str] | tuple[str, ...],
    *,
    feedback_language: str,
    issue_index: int,
) -> tuple[tuple[str, str, str], list[Finding]]:
    """Replace any hint containing an explicit correction cue with a safe nudge."""

    clean: list[str] = []
    findings: list[Finding] = []
    for level, hint in enumerate(hints, start=1):
        flagged = scan_text(hint, field=f"I{issue_index}.hint{level}")
        if flagged:
            findings.extend(flagged)
            clean.append(_safe_fallback(level, feedback_language))
        else:
            clean.append(hint.strip())
    return (clean[0], clean[1], clean[2]), findings


def build_guardrail_report(findings: list[Finding], *, withheld_count: int) -> GuardrailReport:
    passed = not findings
    notes: list[str] = []
    if not passed:
        notes.append("检测到可能直接给出答案的措辞，相关提示已替换为安全的通用苏格拉底式提示。")
    return GuardrailReport(
        passed=passed,
        withheld_count=withheld_count,
        flagged_fields=tuple(sorted({finding.field for finding in findings})),
        notes=tuple(notes),
    )


def safe_rationale(feedback_language: str) -> str:
    if feedback_language.strip().lower().startswith("en"):
        return "This point deserves a slower second look because it may affect how clearly a reader follows your meaning."
    return "这一处值得放慢速度再看一眼：它可能影响读者对句意或逻辑的把握。"


def safe_reflection(index: int, feedback_language: str) -> str:
    """Generic, answer-free reflection prompts used if screening withholds one."""

    english = feedback_language.strip().lower().startswith("en")
    zh = (
        "回看你的原句：你原本想表达什么？读者按字面可能会怎样理解？把意图与形式对照后再决定如何修改。",
        "选一处你打算修改的地方，用“因为……所以……”说出你依据的语言规则，并另造一个例子检验这条规则。",
        "下次写同类作文时，你会为自己设置哪一条修改检查清单？它怎样帮助你把意思表达得更准确？",
    )
    en = (
        "Look back at your sentence: what did you intend to express, and how might a reader understand it literally? Compare intention with form before deciding how to revise.",
        "Choose one revision you plan to make. Explain the language rule behind it using 'because… therefore…', then test that rule on a new example of your own.",
        "The next time you write this kind of text, which item would you put on your personal revision checklist, and how would it help you express your meaning more precisely?",
    )
    bank = en if english else zh
    return bank[index % len(bank)]


def find_excerpt_span(essay: str, excerpt: str) -> tuple[int, int] | None:
    """Locate an LLM-quoted excerpt in the original essay.

    Exact matching is tried first.  A whitespace-tolerant, case-insensitive
    fallback handles harmless quoting differences while still returning offsets
    into the original essay, so the UI always highlights the learner's words.
    """

    needle = (excerpt or "").strip().strip("\"“”'‘’")
    if not needle:
        return None
    start = essay.find(needle)
    if start != -1:
        return start, start + len(needle)
    parts = [re.escape(part) for part in re.split(r"\s+", needle) if part]
    if not parts:
        return None
    pattern = re.compile(r"\s+".join(parts), re.IGNORECASE)
    match = pattern.search(essay)
    if match:
        return match.start(), match.end()
    return None
