from typing import Annotated
from fastapi import APIRouter, Query

from ...schemas.quiz import DifficultyLevel, QuizGradeRequest, QuizGradeResult, QuizQuestionOut
from ...services import quizzes

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.get("", response_model=list[QuizQuestionOut])
def list_questions(
    unit: Annotated[int | None, Query(ge=1, le=4)] = None,
    topic_id: Annotated[str | None, Query()] = None,
    difficulty: Annotated[DifficultyLevel | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[QuizQuestionOut]:
    return quizzes.get_quiz_questions(
        unit=unit,
        topic_id=topic_id,
        difficulty=difficulty,
        limit=limit,
    )


@router.post("/grade", response_model=QuizGradeResult)
def grade(request: QuizGradeRequest) -> QuizGradeResult:
    return quizzes.grade_quiz(request.submissions)
