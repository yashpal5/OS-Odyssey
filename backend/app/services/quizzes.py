"""Quiz service for loading, filtering, and server-side grading of questions."""

from __future__ import annotations

import json
import os
from typing import Any

from ..core.errors import DomainConstraintError, detail
from ..schemas.quiz import (
    DifficultyLevel,
    QuestionGradingResult,
    QuestionType,
    QuizGradeResult,
    QuizQuestionOut,
    QuizSubmission,
)

CONTENT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content")
QUESTIONS_DIR = os.path.join(CONTENT_DIR, "questions")


def _load_all_questions() -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = []
    if not os.path.isdir(QUESTIONS_DIR):
        return questions

    for fname in sorted(os.listdir(QUESTIONS_DIR)):
        if fname.endswith(".json"):
            fpath = os.path.join(QUESTIONS_DIR, fname)
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        questions.extend(data)
            except Exception:
                continue
    return questions


def get_quiz_questions(
    *,
    unit: int | None = None,
    topic_id: str | None = None,
    difficulty: DifficultyLevel | None = None,
    question_type: QuestionType | None = None,
    limit: int = 50,
) -> list[QuizQuestionOut]:
    all_qs = _load_all_questions()
    filtered: list[dict[str, Any]] = []

    for q in all_qs:
        if unit is not None and q.get("unit") != unit:
            continue
        if topic_id is not None and q.get("topic_id") != topic_id:
            continue
        if difficulty is not None and q.get("difficulty") != difficulty:
            continue
        if question_type is not None and q.get("type") != question_type:
            continue
        filtered.append(q)

    # Convert to public question schema (hide correct_answer & explanation)
    res: list[QuizQuestionOut] = []
    for q in filtered[:limit]:
        try:
            q_type = q.get("type", "mcq")
            # Fallback options for true_false if omitted
            options = q.get("options")
            if q_type == "true_false" and not options:
                options = ["True", "False"]

            res.append(
                QuizQuestionOut(
                    id=str(q["id"]),
                    unit=int(q["unit"]),
                    topic_id=str(q.get("topic_id", "")),
                    type=q_type,
                    prompt=str(q["prompt"]),
                    options=options,
                    difficulty=q.get("difficulty", "intermediate"),
                )
            )
        except Exception:
            continue
    return res


def grade_quiz(submissions: list[QuizSubmission]) -> QuizGradeResult:
    all_qs = {q["id"]: q for q in _load_all_questions()}
    grading_results: list[QuestionGradingResult] = []
    correct_count = 0
    import re

    for sub in submissions:
        qid = sub.question_id
        user_ans = sub.answer
        if qid not in all_qs:
            raise DomainConstraintError(
                f"Question with ID '{qid}' not found in question bank.",
                [detail("question_id", "question_not_found")],
            )

        q_data = all_qs[qid]
        correct_ans = q_data["correct_answer"]
        explanation = q_data.get("explanation", "")
        q_type = q_data.get("type", "mcq")

        is_correct = False
        if q_type in ("mcq", "true_false", "viva", "short_answer"):
            is_correct = str(user_ans).strip().lower() == str(correct_ans).strip().lower()
        else:  # numerical
            try:
                # Clean strings if student typed units like '17 ms' or '$14' or '17.0'
                cleaned_u = re.sub(r"[^\d.-]", "", str(user_ans))
                cleaned_c = re.sub(r"[^\d.-]", "", str(correct_ans))
                val_u = float(cleaned_u)
                val_c = float(cleaned_c)
                # Allow 0.15 absolute tolerance or 2% relative tolerance
                is_correct = abs(val_u - val_c) <= 0.15 or (
                    abs(val_c) > 0 and abs(val_u - val_c) / abs(val_c) <= 0.02
                )
            except (ValueError, TypeError):
                is_correct = False

        if is_correct:
            correct_count += 1

        grading_results.append(
            QuestionGradingResult(
                question_id=qid,
                is_correct=is_correct,
                user_answer=user_ans,
                correct_answer=correct_ans,
                explanation=explanation,
            )
        )

    total = len(submissions)
    score_pct = round((correct_count / total) * 100, 1) if total > 0 else 0.0

    return QuizGradeResult(
        total_questions=total,
        correct_count=correct_count,
        score_percent=score_pct,
        results=grading_results,
    )
