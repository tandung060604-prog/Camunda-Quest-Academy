"""Quiz, lab, history, and staged-hint endpoints."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.assessments.schemas import (
    LabAttemptCreate,
    LabAttemptHistoryRead,
    LabAttemptRead,
    LabHintCreate,
    LabHintRead,
    QuizAttemptCreate,
    QuizAttemptHistoryRead,
    QuizAttemptRead,
)
from app.domains.assessments.service import AssessmentService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(prefix="/api", tags=["assessments"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
Locale = Literal["vi", "en"]


def _service(session: Session, curriculum: CurriculumService) -> AssessmentService:
    return AssessmentService(session, curriculum)


@router.post(
    "/quizzes/{quiz_id}/attempts",
    response_model=QuizAttemptRead,
    status_code=status.HTTP_201_CREATED,
)
def submit_quiz(
    quiz_id: str,
    payload: QuizAttemptCreate,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "en",
) -> QuizAttemptRead:
    return _service(session, curriculum).submit_quiz(quiz_id, payload, locale)


@router.get(
    "/learners/{learner_id}/quizzes/{quiz_id}/attempts",
    response_model=list[QuizAttemptHistoryRead],
)
def quiz_history(
    learner_id: str,
    quiz_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> list[QuizAttemptHistoryRead]:
    return _service(session, curriculum).quiz_history(learner_id, quiz_id)


@router.post(
    "/labs/{lab_id}/attempts",
    response_model=LabAttemptRead,
    status_code=status.HTTP_201_CREATED,
)
def submit_lab(
    lab_id: str,
    payload: LabAttemptCreate,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "en",
) -> LabAttemptRead:
    return _service(session, curriculum).submit_lab(lab_id, payload, locale)


@router.get(
    "/learners/{learner_id}/labs/{lab_id}/attempts",
    response_model=list[LabAttemptHistoryRead],
)
def lab_history(
    learner_id: str,
    lab_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> list[LabAttemptHistoryRead]:
    return _service(session, curriculum).lab_history(learner_id, lab_id)


@router.post("/labs/{lab_id}/hints", response_model=LabHintRead)
def next_hint(
    lab_id: str,
    payload: LabHintCreate,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "en",
) -> LabHintRead:
    return _service(session, curriculum).next_hint(lab_id, payload.learner_id, locale)
