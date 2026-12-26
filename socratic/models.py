"""Typed domain models shared by the demo and live-AI engines."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class TextMetrics:
    """Descriptive, deterministic metrics computed locally from the essay."""

    word_count: int
    sentence_count: int
    mean_sentence_length: float
    long_sentence_ratio: float
    sentence_length_sd: float
    mtld: float
    mattr: float
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    sentence_word_counts: tuple[int, ...] = field(default_factory=tuple, repr=False)

    def as_dict(self, *, include_sentences: bool = False) -> dict[str, Any]:
        data = asdict(self)
        if not include_sentences:
            data.pop("sentence_word_counts")
        return data


@dataclass(frozen=True)
class Issue:
    """One teachable point, anchored to a verbatim excerpt of the learner's text."""

    category: str
    excerpt: str
    rationale: str
    hints: tuple[str, str, str]
    span: tuple[int, int] | None = field(default=None, compare=False, repr=False)


@dataclass(frozen=True)
class ReflectionPrompt:
    """A guided reflection question with its pedagogical focus."""

    focus: str
    question: str


@dataclass(frozen=True)
class GuardrailReport:
    """Result of the deterministic 'no direct answer' screening pass."""

    passed: bool
    withheld_count: int = 0
    flagged_fields: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class FeedbackReport:
    """Everything the interface needs to render one formative feedback cycle."""

    title: str
    cefr: str
    genre: str
    feedback_language: str
    engine: str
    model: str | None
    essay: str
    metrics: TextMetrics
    strengths: tuple[str, ...]
    issues: tuple[Issue, ...]
    reflections: tuple[ReflectionPrompt, ...]
    guardrail: GuardrailReport
    sample_id: str | None = None

    @property
    def engine_label(self) -> str:
        engine = self.engine.strip().lower()
        if engine == "demo":
            return "内置示例 · 离线演示"
        names = {"deepseek": "DeepSeek", "openai": "OpenAI"}
        return f"{names.get(engine, self.engine)} · {self.model or '未指定模型'}"

    def as_dict(self) -> dict[str, Any]:
        """Plain-dict representation suitable for JSON export or inspection."""

        data = asdict(self)
        data["metrics"] = self.metrics.as_dict(include_sentences=True)
        return data
