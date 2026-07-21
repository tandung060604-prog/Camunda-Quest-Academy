"""JSON API for the reviewed 14-stage practice track."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.auth.schemas import AuthPrincipal
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.practice.schemas import (
    PracticeDayStateRead,
    PracticeReviewCreate,
    PracticeReviewResultRead,
    PracticeSubmissionCreate,
    PracticeSubmissionQueueItem,
    PracticeTrackRead,
    PracticeTrackStateRead,
)
from app.domains.practice.service import PracticeService
from app.web.auth_context import require_admin

router = APIRouter(prefix="/api", tags=["practice"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
AdminDependency = Annotated[AuthPrincipal, Depends(require_admin)]


def _service(
    session: SessionDependency, curriculum: CurriculumDependency
) -> PracticeService:
    return PracticeService(session, curriculum)


@router.get(
    "/practice-tracks/camunda-7-14-day",
    response_model=PracticeTrackRead,
)
def practice_track(
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> PracticeTrackRead:
    return _service(session, curriculum).public_track()


@router.get(
    "/learners/{learner_id}/practice-tracks/camunda-7-14-day",
    response_model=PracticeTrackStateRead,
)
def learner_practice_track(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> PracticeTrackStateRead:
    return _service(session, curriculum).learner_track(learner_id)


@router.post(
    "/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/{day_id}/submit",
    response_model=PracticeDayStateRead,
    status_code=status.HTTP_201_CREATED,
)
def submit_practice_day(
    learner_id: str,
    day_id: str,
    payload: PracticeSubmissionCreate,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> PracticeDayStateRead:
    return _service(session, curriculum).submit(learner_id, day_id, payload)


@router.get(
    "/admin/practice-submissions",
    response_model=list[PracticeSubmissionQueueItem],
)
def practice_review_queue(
    session: SessionDependency,
    curriculum: CurriculumDependency,
    _admin: AdminDependency,
) -> list[PracticeSubmissionQueueItem]:
    return _service(session, curriculum).review_queue()


@router.post(
    "/admin/practice-submissions/{submission_id}/review",
    response_model=PracticeReviewResultRead,
)
def review_practice_day(
    submission_id: int,
    payload: PracticeReviewCreate,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    admin: AdminDependency,
) -> PracticeReviewResultRead:
    return _service(session, curriculum).review(
        submission_id,
        admin.account_id,
        payload,
    )
