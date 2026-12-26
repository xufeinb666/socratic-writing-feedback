"""Deterministic text analysis for L2 English essays.

Only descriptive surface features are computed here.  None of these values is
presented as a proficiency score, and the AI layer never invents the numbers.
"""

from __future__ import annotations

import math
import re
import statistics
from collections import Counter

import textstat

from .models import TextMetrics

MIN_WORDS = 30
MAX_WORDS = 1200
LONG_SENTENCE_WORDS = 25
MTLD_THRESHOLD = 0.72
MATTR_WINDOW = 50

_ABBREVIATIONS = (
    "Mr",
    "Mrs",
    "Ms",
    "Dr",
    "Prof",
    "Sr",
    "Jr",
    "St",
    "vs",
    "etc",
    "e.g",
    "i.e",
    "U.S",
    "U.K",
)
_DOT = "\u2024"  # one-dot leader: temporarily protects abbreviation periods
_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[’'\-][A-Za-z0-9]+)*")
_LEXICAL_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")


class EssayValidationError(ValueError):
    """Raised when the input cannot support a meaningful analysis."""


def normalize_essay(text: str) -> str:
    """Normalise line endings and outer whitespace without rewriting the essay."""

    if text is None:
        return ""
    text = str(text).replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    return text.strip()


def count_words(text: str) -> int:
    """Count word-like tokens; contractions and hyphenated compounds count once."""

    return len(_WORD_RE.findall(text))


def validate_essay(text: str) -> str:
    """Return the cleaned essay or raise a learner-friendly validation error."""

    cleaned = normalize_essay(text)
    if not cleaned:
        raise EssayValidationError("请先粘贴一篇英文作文，再开始诊断。")
    english_words = re.findall(r"[A-Za-z]+(?:[’'\-][A-Za-z]+)*", cleaned)
    total_words = count_words(cleaned)
    if len(english_words) < MIN_WORDS:
        raise EssayValidationError(
            f"目前只检测到 {len(english_words)} 个英文单词。至少需要 {MIN_WORDS} 个英文单词，"
            "指标和反馈才有基本的语境可依。"
        )
    if total_words > MAX_WORDS:
        raise EssayValidationError(
            f"目前有 {total_words} 个词。为保证反馈聚焦，请每次提交不超过 {MAX_WORDS} 词的作文。"
        )
    if len(cleaned) > 14000:
        raise EssayValidationError("文本过长，请将作文控制在 1200 个英文单词以内。")
    distinct_english = {word.lower() for word in english_words}
    if len(distinct_english) < 8:
        raise EssayValidationError(
            "检测到的英文词汇过于单一，无法进行有意义的文本分析。请粘贴一篇完整的英文作文。"
        )
    return cleaned


def _protect_periods(paragraph: str) -> str:
    protected = paragraph
    for abbreviation in _ABBREVIATIONS:
        protected = re.sub(
            rf"(?<![A-Za-z]){re.escape(abbreviation)}\.",
            lambda m: m.group(0)[:-1] + _DOT,
            protected,
            flags=re.IGNORECASE,
        )
    # Decimal numbers and single-letter initials (e.g. J. K. Rowling).
    protected = re.sub(r"(?<=\d)\.(?=\d)", _DOT, protected)
    protected = re.sub(r"(?<![A-Za-z])([A-Z])\.(?=\s*[A-Z])", rf"\1{_DOT}", protected)
    return protected


def _split_paragraph(paragraph: str) -> list[str]:
    protected = _protect_periods(paragraph.strip())
    if not protected:
        return []
    sentences: list[str] = []
    start = 0
    index = 0
    length = len(protected)
    closing = "\"'”’)]"
    terminal = ".!?…"
    while index < length:
        if protected[index] not in terminal:
            index += 1
            continue
        end_of_punctuation = index + 1
        while end_of_punctuation < length and protected[end_of_punctuation] in terminal:
            end_of_punctuation += 1
        end_of_closers = end_of_punctuation
        while end_of_closers < length and protected[end_of_closers] in closing:
            end_of_closers += 1
        if end_of_closers >= length or protected[end_of_closers].isspace():
            piece = protected[start:end_of_closers].replace(_DOT, ".").strip()
            if piece:
                sentences.append(piece)
            start = end_of_closers
            index = end_of_closers
        else:
            index = end_of_punctuation
    if start < length:
        piece = protected[start:].replace(_DOT, ".").strip()
        if piece:
            sentences.append(piece)
    # A paragraph written without terminal punctuation is still one sentence.
    if not sentences and paragraph.strip():
        sentences = [paragraph.strip()]
    return sentences


def split_sentences(text: str) -> list[str]:
    """Lightweight English sentence splitter with common abbreviation guards.

    This is deliberately transparent rather than a full NLP pipeline.  It is
    adequate for the short EFL essays this tool targets; known limitations are
    documented in the README.
    """

    normalised = normalize_essay(text)
    if not normalised:
        return []
    # Blank lines delimit paragraphs; single line wraps inside a paragraph are
    # treated as spaces so a hard-wrapped sentence is not cut in half.
    normalised = re.sub(r"\n\s*\n+", "\n\n", normalised)
    normalised = re.sub(r"(?<!\n)\n(?!\n)", " ", normalised)
    sentences: list[str] = []
    for paragraph in normalised.split("\n\n"):
        compact = re.sub(r"[ \t]+", " ", paragraph).strip()
        if compact:
            sentences.extend(_split_paragraph(compact))
    return sentences


def lexical_tokens(text: str) -> list[str]:
    """Lower-case word tokens used for lexical-diversity indices."""

    lowered = text.lower().replace("’", "'")
    return _LEXICAL_RE.findall(lowered)


def mtld(tokens: list[str], threshold: float = MTLD_THRESHOLD) -> float:
    """Bidirectional Measure of Textual Lexical Diversity (McCarthy, 2005).

    MTLD is the mean length (in tokens) of sequential textual factors that keep
    a moving type-token ratio above ``threshold``.  Averaging the forward and
    backward passes reduces sensitivity to where the text begins and ends.
    """

    if not tokens:
        return 0.0

    def one_direction(sequence: list[str]) -> float:
        factors = 0.0
        types: set[str] = set()
        factor_length = 0
        for token in sequence:
            types.add(token)
            factor_length += 1
            if len(types) / factor_length <= threshold:
                factors += 1.0
                types.clear()
                factor_length = 0
        if factor_length:
            ttr = len(types) / factor_length
            factors += (1.0 - ttr) / (1.0 - threshold)
        # For a very short, unusually diverse sequence the moving TTR may never
        # reach the threshold and the partial factor can be zero.  Returning
        # the observed length is a conservative finite fallback; MTLD for short
        # texts should always be read with caution (see README limitations).
        return len(sequence) / factors if factors > 0 else float(len(sequence))

    return (one_direction(tokens) + one_direction(list(reversed(tokens)))) / 2.0


def mattr(tokens: list[str], window: int = MATTR_WINDOW) -> float:
    """Moving-Average Type-Token Ratio (Covington & McFall, 2010)."""

    if not tokens:
        return 0.0
    if len(tokens) <= window:
        return len(set(tokens)) / len(tokens)
    counts: Counter[str] = Counter(tokens[:window])
    distinct = len(counts)
    total = distinct
    for index in range(window, len(tokens)):
        outgoing = tokens[index - window]
        counts[outgoing] -= 1
        if counts[outgoing] == 0:
            distinct -= 1
        incoming = tokens[index]
        if counts[incoming] == 0:
            distinct += 1
        counts[incoming] += 1
        total += distinct
    return total / ((len(tokens) - window + 1) * window)


def analyze_text(text: str) -> TextMetrics:
    """Compute the local language profile for an English essay."""

    cleaned = validate_essay(text)
    sentences = split_sentences(cleaned)
    pairs = [(sentence, count_words(sentence)) for sentence in sentences]
    # Guard against a punctuation-only fragment with zero words.
    pairs = [(sentence, count) for sentence, count in pairs if count > 0]
    sentences = [sentence for sentence, _ in pairs]
    counts = [count for _, count in pairs]
    total_words = sum(counts)
    if not counts or total_words == 0:
        raise EssayValidationError("没有识别到完整的英文句子，请检查标点和输入内容。")

    sentence_count = len(counts)
    mean_length = total_words / sentence_count
    long_count = sum(1 for count in counts if count >= LONG_SENTENCE_WORDS)
    sd = statistics.pstdev(counts) if sentence_count > 1 else 0.0

    tokens = lexical_tokens(cleaned)
    # Readability is delegated to Textstat, as specified in the project brief.
    flesch = float(textstat.flesch_reading_ease(cleaned))
    fk_grade = float(textstat.flesch_kincaid_grade(cleaned))
    if not math.isfinite(flesch) or not math.isfinite(fk_grade):
        raise EssayValidationError("Textstat 无法为该文本计算可读性，请检查是否主要为英文。")

    return TextMetrics(
        word_count=total_words,
        sentence_count=sentence_count,
        mean_sentence_length=round(mean_length, 1),
        long_sentence_ratio=round(long_count / sentence_count, 3),
        sentence_length_sd=round(sd, 1),
        mtld=round(mtld(tokens), 1),
        mattr=round(mattr(tokens), 3),
        flesch_reading_ease=round(flesch, 1),
        flesch_kincaid_grade=round(fk_grade, 1),
        sentence_word_counts=tuple(counts),
    )


def readability_band(score: float) -> str:
    """Plain-language label for a Flesch Reading Ease value (English norms)."""

    if score >= 90:
        return "非常容易"
    if score >= 80:
        return "容易"
    if score >= 70:
        return "较容易"
    if score >= 60:
        return "标准"
    if score >= 50:
        return "较难"
    if score >= 30:
        return "难"
    return "很难"


def describe_syntax(metrics: TextMetrics) -> list[str]:
    """Neutral, non-evaluative reading aids for the syntax card."""

    mean = metrics.mean_sentence_length
    if mean < 12:
        length_note = "以短句为主"
    elif mean < 20:
        length_note = "句长适中"
    elif mean < 28:
        length_note = "句长偏长"
    else:
        length_note = "长句密集"
    long_pct = metrics.long_sentence_ratio * 100
    if long_pct >= 30:
        long_note = "长句占比较高"
    elif long_pct > 0:
        long_note = "有少量长句"
    else:
        long_note = "没有 25 词以上的长句"
    if metrics.sentence_count < 2:
        rhythm_note = "句子过少，暂不判断节奏"
    elif metrics.sentence_length_sd >= 8:
        rhythm_note = "长短句起伏明显"
    elif metrics.sentence_length_sd >= 4:
        rhythm_note = "长短句有一定变化"
    else:
        rhythm_note = "句长较为整齐"
    return [length_note, long_note, rhythm_note]


def describe_lexis(metrics: TextMetrics) -> list[str]:
    """Neutral reading aids for the lexical-richness card."""

    if metrics.mtld >= 100:
        mtld_note = "词汇变化较丰富"
    elif metrics.mtld >= 70:
        mtld_note = "词汇有一定变化"
    elif metrics.mtld >= 50:
        mtld_note = "词汇变化中等"
    else:
        mtld_note = "重复用词较多"
    mattr_note = "局部窗口内用词多样性" + ("较高" if metrics.mattr >= 0.75 else "中等" if metrics.mattr >= 0.65 else "偏低")
    return [mtld_note, mattr_note]
