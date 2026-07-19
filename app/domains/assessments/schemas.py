"""Transport schemas for quiz and lab engines."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class QuizAttemptCreate(BaseModel):
    learner_id: str = Field(min_length=1)
    answers: dict[str, str] = Field(min_length=1)


class QuizFeedbackRead(BaseModel):
    question_id: str
    correct: bool
    stage: Literal[
        "correct",
        "misconception",
        "conceptual_hint",
        "similar_example",
        "full_solution",
    ]
    message: str
    correct_answer: str | None = None


class QuizAttemptRead(BaseModel):
    attempt_id: int
    quiz_id: str
    attempt_number: int
    score: int
    passed: bool
    feedback: list[QuizFeedbackRead]
    xp_awarded: int
    best_score: int


class QuizAttemptHistoryRead(BaseModel):
    id: int
    quiz_id: str
    attempt_number: int
    score: int
    passed: bool
    answers: dict[str, str]
    feedback: list[QuizFeedbackRead]
    xp_awarded: int
    completed_at: datetime


class LabAttemptCreate(BaseModel):
    learner_id: str = Field(min_length=1)
    submission: dict[str, Any]


class LabCheckRead(BaseModel):
    id: str
    passed: bool
    message: str


class LabAttemptRead(BaseModel):
    attempt_id: int
    lab_id: str
    attempt_number: int
    passed: bool
    checks: list[LabCheckRead]
    hints_used: int
    xp_awarded: int


class LabAttemptHistoryRead(BaseModel):
    id: int
    lab_id: str
    attempt_number: int
    passed: bool
    submission: dict[str, Any]
    checks: list[LabCheckRead]
    hints_used: int
    xp_awarded: int
    completed_at: datetime


class LabHintCreate(BaseModel):
    learner_id: str = Field(min_length=1)


class LabHintRead(BaseModel):
    lab_id: str
    hint_number: int
    stage: Literal[
        "misconception", "conceptual_hint", "similar_example", "full_solution"
    ]
    message: str
    bonus_available: bool
