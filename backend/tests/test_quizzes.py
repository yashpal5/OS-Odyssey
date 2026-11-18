"""Unit tests for the Quiz service and grading engine."""

import pytest

from backend.app.core.errors import DomainConstraintError
from backend.app.schemas.quiz import QuizSubmission
from backend.app.services.quizzes import get_quiz_questions, grade_quiz


def test_get_quiz_questions_all():
    qs = get_quiz_questions(limit=50)
    assert len(qs) >= 15
    for q in qs:
        # Verify student-facing schema does not leak answers
        assert not hasattr(q, "correct_answer")
        assert not hasattr(q, "explanation")


def test_get_quiz_questions_filter_unit():
    qs_u1 = get_quiz_questions(unit=1)
    assert len(qs_u1) >= 5
    for q in qs_u1:
        assert q.unit == 1

    qs_u2 = get_quiz_questions(unit=2)
    assert len(qs_u2) >= 4
    for q in qs_u2:
        assert q.unit == 2


def test_get_quiz_questions_filter_types():
    num_qs = get_quiz_questions(question_type="numerical")
    assert len(num_qs) >= 10
    for q in num_qs:
        assert q.type == "numerical"

    viva_qs = get_quiz_questions(question_type="viva")
    assert len(viva_qs) >= 4
    for q in viva_qs:
        assert q.type == "viva"


def test_grade_quiz_mcq_and_numerical():
    # Submit 1 correct MCQ and 1 correct numerical with units, 1 wrong numerical
    subs = [
        QuizSubmission(
            question_id="u1-q01",
            answer="Shortest Job First (SJF / non-preemptive)",
        ),
        QuizSubmission(
            question_id="u1-q02",
            answer="17.0 ms",  # should parse float 17.0 and pass
        ),
        QuizSubmission(
            question_id="u2-q03",
            answer=99.0,  # wrong (correct is 2.0)
        ),
    ]
    res = grade_quiz(subs)
    assert res.total_questions == 3
    assert res.correct_count == 2
    assert res.score_percent == 66.7
    assert res.results[0].is_correct is True
    assert res.results[1].is_correct is True
    assert res.results[2].is_correct is False
    assert "explanation" in res.results[0].explanation.lower() or len(res.results[0].explanation) > 0


def test_grade_quiz_invalid_question_id():
    subs = [QuizSubmission(question_id="non-existent-id", answer="some-ans")]
    with pytest.raises(DomainConstraintError):
        grade_quiz(subs)
