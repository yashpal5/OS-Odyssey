from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

QuestionType = Literal["mcq", "numerical", "true_false", "short_answer", "viva"]
DifficultyLevel = Literal["beginner", "intermediate", "advanced"]


class QuizQuestionOut(BaseModel):
    id: str
    unit: int
    topic_id: str
    type: QuestionType
    prompt: str
    options: list[str] | None = None  # None for numerical
    difficulty: DifficultyLevel


class QuizSubmission(BaseModel):
    question_id: str
    answer: str | float | int


class QuestionGradingResult(BaseModel):
    question_id: str
    is_correct: bool
    user_answer: str | float | int
    correct_answer: str | float | int
    explanation: str


class QuizGradeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submissions: list[QuizSubmission] = Field(min_length=1, max_length=100)


class QuizGradeResult(BaseModel):
    total_questions: int
    correct_count: int
    score_percent: float
    results: list[QuestionGradingResult]
