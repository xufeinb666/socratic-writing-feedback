"""Tests for the two-stage live feedback pipeline with a scripted fake LLM."""

from __future__ import annotations

from typing import Any

import pytest

from socratic.engine import FeedbackEngine, FeedbackEngineError
from socratic.text_metrics import EssayValidationError

ESSAY = (
    "Last week I go to the park with my friends. We plays football for two hours and we felt very happy. "
    "In the evening, we eat some noodles together. I think it was a good day because I enjoy spending "
    "time with my friends."
)

DIAGNOSIS: dict[str, Any] = {
    "title": "A Day in the Park",
    "strengths": [
        "Your narrative follows a clear time sequence from afternoon to evening.",
        "The ending explains why the day mattered to you.",
    ],
    "issues": [
        {
            "category": "Tense consistency",
            "excerpt": "I go to the park",
            "rationale": "The opening time phrase places the event in the past, but this verb does not yet match that time frame.",
        },
        {
            "category": "Subject–verb agreement",
            "excerpt": "We plays football",
            "rationale": "The subject is a group of people, so a reader may pause at the singular-looking verb form.",
        },
    ],
}

SCAFFOLD: dict[str, Any] = {
    "scaffolds": [
        {
            "issue_id": "I1",
            "hints": [
                "Read the opening time phrase. When did the trip happen? Now look at the verb in I go to the park.",
                "When a narrative describes a finished past event, what form does the main verb take? Recall the rule before you change anything.",
                "Say the sentence aloud with yesterday in mind. Does the verb sound like a completed past event? Test your idea and explain it.",
            ],
        },
        {
            "issue_id": "I2",
            "hints": [
                "Find the subject that performs plays football. Is it one person or more than one?",
                "In the simple present, how does the verb agree with a plural subject such as we?",
                "Substitute a plural noun phrase you know well for we, read the clause aloud, and then explain which form fits.",
            ],
        },
    ],
    "reflection_questions": [
        {"focus": "Intention ↔ form", "question": "What time did you intend to describe in your opening, and how might a reader locate it from your verb forms?"},
        {"focus": "Hypothesis testing", "question": "Choose one verb you changed. How would you explain its rule to a classmate, and what new sentence could test that explanation?"},
        {"focus": "Transfer", "question": "In your next narrative, how will you monitor time reference and subject–verb agreement before submitting your draft?"},
    ],
}


class FakeLLM:
    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.responses = responses
        self.calls: list[dict[str, str]] = []

    def complete_json(self, *, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        self.calls.append({"system": system_prompt, "user": user_prompt})
        return self.responses[len(self.calls) - 1]


def make_engine(responses: list[dict[str, Any]]) -> tuple[FeedbackEngine, FakeLLM]:
    fake = FakeLLM(responses)
    return FeedbackEngine(fake, provider="deepseek", model="deepseek-chat"), fake


def test_two_stage_pipeline_assembles_report_and_prompts() -> None:
    engine, fake = make_engine([DIAGNOSIS, SCAFFOLD])
    report = engine.analyze(
        ESSAY,
        title="",
        cefr_level="B1",
        genre="Narrative",
        task_prompt="Write about a memorable day.",
        feedback_language="English",
    )
    assert len(fake.calls) == 2
    assert "Socratic Writing Feedback" in fake.calls[0]["system"]
    assert fake.calls[0]["system"] == fake.calls[1]["system"]
    assert ESSAY in fake.calls[0]["user"]
    assert "Write about a memorable day." in fake.calls[0]["user"]
    assert '"mean_sentence_length"' in fake.calls[0]["user"]
    # The second stage receives the normalised diagnosis with stable IDs.
    assert '"issue_id": "I1"' in fake.calls[1]["user"]
    assert "Tense consistency" in fake.calls[1]["user"]
    assert report.title == "A Day in the Park"  # generated because title input was blank
    assert report.engine == "deepseek"
    assert report.model == "deepseek-chat"
    assert report.engine_label == "DeepSeek · deepseek-chat"
    assert report.cefr == "B1"
    assert report.genre == "Narrative"
    assert report.feedback_language == "English"
    assert len(report.issues) == 2
    assert [issue.excerpt for issue in report.issues] == ["I go to the park", "We plays football"]
    assert [issue.category for issue in report.issues] == ["Tense consistency", "Subject–verb agreement"]
    assert all(len(issue.hints) == 3 for issue in report.issues)
    assert len(report.reflections) == 3
    assert report.reflections[0].focus == "Intention ↔ form"
    assert report.guardrail.passed
    assert report.strengths[0].startswith("Your narrative")
    assert report.metrics.word_count > 30


def test_user_title_takes_precedence() -> None:
    engine, _ = make_engine([DIAGNOSIS, SCAFFOLD])
    report = engine.analyze(ESSAY, title="  My Park Day  ", feedback_language="English")
    assert report.title == "My Park Day"


def test_direct_answers_are_sanitised_across_hints_rationale_and_reflection() -> None:
    bad_diagnosis = {
        "title": "A Day in the Park",
        "strengths": ["You narrate a clear sequence of events."],
        "issues": [
            {
                "category": "Tense consistency",
                "excerpt": "I go to the park",
                "rationale": "The correct form is went here.",
            }
        ],
    }
    bad_scaffold = {
        "scaffolds": [
            {
                "issue_id": "I1",
                "hints": [
                    "Look at the time phrase and the verb.",
                    "You should use 'went' in this sentence.",
                    "Compare the time phrase with the verb form.",
                ],
            }
        ],
        "reflection_questions": [
            {"focus": "Intention", "question": "Replace go with went. What did you intend?"},
            {"focus": "Testing", "question": "What rule would you explain to a classmate?"},
            {"focus": "Transfer", "question": "How will you monitor time reference in your next story?"},
        ],
    }
    engine, _ = make_engine([bad_diagnosis, bad_scaffold])
    report = engine.analyze(ESSAY, feedback_language="English")
    assert not report.guardrail.passed
    assert report.guardrail.withheld_count == 3
    assert report.guardrail.flagged_fields == ("I1.hint2", "I1.rationale", "reflection1")
    assert "went" not in report.issues[0].rationale.lower()
    assert "went" not in report.issues[0].hints[1].lower()
    assert report.issues[0].hints[0] == "Look at the time phrase and the verb."
    assert "went" not in report.reflections[0].question.lower()
    assert report.reflections[1].question == "What rule would you explain to a classmate?"
    assert report.reflections[2].question.startswith("How will you monitor")
    assert report.guardrail.notes


def test_unlocatable_excerpts_are_dropped_but_valid_ones_survive() -> None:
    diagnosis = {
        "title": "Park",
        "strengths": ["Good detail."],
        "issues": [
            {"category": "Invented", "excerpt": "a sentence that is not there", "rationale": "Should be dropped."},
            DIAGNOSIS["issues"][0],
        ],
    }
    scaffold = {
        "scaffolds": [
            {
                "issue_id": "I1",
                "hints": ["Notice one.", "Focus on rule.", "Try it yourself."],
            }
        ],
        "reflection_questions": SCAFFOLD["reflection_questions"],
    }
    engine, _ = make_engine([diagnosis, scaffold])
    report = engine.analyze(ESSAY, feedback_language="English")
    assert len(report.issues) == 1
    assert report.issues[0].excerpt == "I go to the park"
    assert report.issues[0].span is not None


def test_all_unlocatable_or_empty_issues_raise_friendly_error() -> None:
    bad = {"title": "Park", "strengths": [], "issues": [{"category": "X", "excerpt": "missing words", "rationale": "Y"}]}
    engine, fake = make_engine([bad])
    with pytest.raises(FeedbackEngineError, match="准确定位"):
        engine.analyze(ESSAY, feedback_language="English")
    assert len(fake.calls) == 1  # no second paid call after unusable diagnosis


@pytest.mark.parametrize(
    "bad_scaffold",
    [
        {"reflection_questions": []},
        {"scaffolds": [], "reflection_questions": SCAFFOLD["reflection_questions"]},
        {"scaffolds": [{"issue_id": "I1", "hints": ["only one"]}], "reflection_questions": SCAFFOLD["reflection_questions"]},
        {"scaffolds": SCAFFOLD["scaffolds"], "reflection_questions": SCAFFOLD["reflection_questions"][:2]},
    ],
)
def test_malformed_scaffold_raises_instead_of_showing_broken_feedback(bad_scaffold: dict[str, Any]) -> None:
    engine, _ = make_engine([DIAGNOSIS, bad_scaffold])
    with pytest.raises(FeedbackEngineError):
        engine.analyze(ESSAY, feedback_language="English")


def test_too_short_essay_is_rejected_before_any_api_call() -> None:
    engine, fake = make_engine([DIAGNOSIS, SCAFFOLD])
    with pytest.raises(EssayValidationError):
        engine.analyze("This is too short.", feedback_language="English")
    assert fake.calls == []


def test_missing_strengths_get_grounded_fallback_and_five_issues_truncate_to_four() -> None:
    essay = (
        "Last week I go to the park. We plays football. She run very fast. He do not like rain. "
        "They was happy. I buy some food. We eat together. The sky is blue. We walk home. It were a good day. "
        "My friends is kind. I am happy."
    )
    diagnosis = {
        "title": "A Day",
        "strengths": [],
        "issues": [
            {"category": "Tense", "excerpt": "I go to the park", "rationale": "Time reference."},
            {"category": "Agreement", "excerpt": "We plays football", "rationale": "Subject number."},
            {"category": "Agreement", "excerpt": "She run", "rationale": "Subject number."},
            {"category": "Agreement", "excerpt": "He do not like rain", "rationale": "Auxiliary form."},
            {"category": "Tense", "excerpt": "It were a good day", "rationale": "Past agreement."},
        ],
    }
    scaffolds = {
        "scaffolds": [
            {"issue_id": f"I{i}", "hints": ["Notice it.", "Focus on the rule.", "Try a test."]}
            for i in range(1, 5)
        ],
        "reflection_questions": SCAFFOLD["reflection_questions"],
    }
    engine, _ = make_engine([diagnosis, scaffolds])
    report = engine.analyze(essay, feedback_language="English")
    assert len(report.issues) == 4
    assert report.strengths == ("你已经完成了完整的表意尝试；接下来由你决定把哪一处作为修改起点。",)
    assert report.title == "A Day"
