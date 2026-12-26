"""Tests for deterministic language-profile calculations."""

from __future__ import annotations

import math

import pytest

from socratic.demo import get_demo_sample
from socratic.text_metrics import (
    EssayValidationError,
    analyze_text,
    count_words,
    describe_lexis,
    describe_syntax,
    lexical_tokens,
    mattr,
    mtld,
    normalize_essay,
    readability_band,
    split_sentences,
    validate_essay,
)


def test_normalize_and_validate() -> None:
    raw = "  Hello\r\nworld.\tThis is a test.  "
    assert normalize_essay(raw) == "Hello\nworld.\tThis is a test."
    with pytest.raises(EssayValidationError, match="请先粘贴"):
        validate_essay("   ")
    with pytest.raises(EssayValidationError, match="至少需要"):
        validate_essay("This essay is far too short to analyse meaningfully.")


def test_validate_rejects_overlong_text() -> None:
    with pytest.raises(EssayValidationError, match="不超过"):
        validate_essay("word " * 1201)


def test_validate_requires_english_content() -> None:
    with pytest.raises(EssayValidationError, match="英文单词"):
        validate_essay("这是一段中文文字，包含 lots of letters but not enough English words. " * 3)


def test_count_words_contractions_and_hyphens() -> None:
    assert count_words("It's a well-known, 21st-century example.") == 5


def test_sentence_splitter_handles_abbreviations_and_decimals() -> None:
    text = 'Dr. Smith paid $3.50. Did he? Yes... "Great." She smiled.'
    assert split_sentences(text) == [
        "Dr. Smith paid $3.50.",
        "Did he?",
        "Yes...",
        '"Great."',
        "She smiled.",
    ]


def test_sentence_splitter_handles_paragraphs_and_hard_wraps() -> None:
    text = "First line of\none sentence. Second sentence.\n\nAnother paragraph here."
    assert split_sentences(text) == [
        "First line of one sentence.",
        "Second sentence.",
        "Another paragraph here.",
    ]


def test_lexical_tokens_normalise_case_and_apostrophes() -> None:
    assert lexical_tokens("Students’ ideas; students' work — well-known.") == [
        "students",
        "ideas",
        "students",
        "work",
        "well",
        "known",
    ]


def test_mtld_reaction_to_repetition_and_direction_symmetry() -> None:
    diverse = lexical_tokens(
        "The curious student examined several unusual plants while her classmates "
        "discussed ordinary homework quietly in the bright laboratory. Later everyone "
        "wrote thoughtful reflections about green leaves, small insects and patient observation."
    )
    repeated = ["the"] * len(diverse)
    assert mtld(diverse) > mtld(repeated)
    assert math.isclose(mtld(diverse), mtld(list(reversed(diverse))), rel_tol=1e-12)
    assert mtld([]) == 0.0
    # Finite fallback for extremely short all-distinct sequences.
    assert mtld(["alpha", "beta", "gamma", "delta"]) == 4.0


def test_mattr_known_small_examples() -> None:
    assert math.isclose(mattr(["a", "b", "a", "c"], window=2), 1.0)
    assert math.isclose(mattr(["a", "a", "b"], window=2), 0.75)
    assert mattr([], window=2) == 0.0


def test_flagship_metric_values_are_reproducible() -> None:
    report = get_demo_sample("narrative_b1")
    metrics = analyze_text(report["text"])
    assert metrics.word_count == 192
    assert metrics.sentence_count == 14
    assert metrics.mean_sentence_length == 13.7
    assert metrics.long_sentence_ratio == 0.071
    assert metrics.sentence_length_sd == 5.0
    assert metrics.mtld == 116.2
    assert metrics.mattr == 0.81
    assert metrics.flesch_reading_ease == 80.6
    assert metrics.flesch_kincaid_grade == 5.4
    assert metrics.sentence_word_counts[-1] == 26
    assert len(metrics.sentence_word_counts) == metrics.sentence_count
    assert metrics.as_dict() == {
        "word_count": 192,
        "sentence_count": 14,
        "mean_sentence_length": 13.7,
        "long_sentence_ratio": 0.071,
        "sentence_length_sd": 5.0,
        "mtld": 116.2,
        "mattr": 0.81,
        "flesch_reading_ease": 80.6,
        "flesch_kincaid_grade": 5.4,
    }
    assert "sentence_word_counts" not in metrics.as_dict()
    assert len(metrics.as_dict(include_sentences=True)["sentence_word_counts"]) == 14


def test_b2_profile_and_readability_is_not_a_proficiency_score() -> None:
    report = get_demo_sample("argument_b2")
    metrics = analyze_text(report["text"])
    assert metrics.word_count == 237
    assert metrics.sentence_count == 15
    assert metrics.mtld == 136.0
    assert metrics.flesch_reading_ease == 43.0
    # FRE is normed on native readers: an advanced L2 argument can look "difficult".
    assert readability_band(metrics.flesch_reading_ease) == "难"


@pytest.mark.parametrize(
    ("score", "label"),
    [(95, "非常容易"), (85, "容易"), (75, "较容易"), (65, "标准"), (55, "较难"), (40, "难"), (10, "很难")],
)
def test_readability_band(score: float, label: str) -> None:
    assert readability_band(score) == label


def test_descriptive_helpers_cover_short_and_long_patterns() -> None:
    short = analyze_text(
        "I like my school. It is very clean. My teachers are kind to every student. "
        "We read many interesting books in the library every afternoon after our classes. "
        "I also play basketball with my good friends on the playground. "
        "On weekends, I often help my parents do some housework at home. "
        "I think my school life is busy but very happy and I want to learn more new things."
    )
    notes = describe_syntax(short)
    assert len(notes) == 3
    assert isinstance(notes[0], str) and notes[0]
    assert describe_lexis(short)


def test_analyze_text_rejects_non_english_even_with_spaced_letters() -> None:
    with pytest.raises(EssayValidationError):
        analyze_text("a " * 40)
