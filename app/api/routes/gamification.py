"""Progress, levels, badges, quests, streak, and lesson completion APIs."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.gamification.schemas import (
    BadgeRead,
    CultivationRead,
    GamificationRead,
    LearnerProgressRead,
    LessonCompletionRead,
    QuestRead,
)
from app.domains.gamification.service import GamificationService

router = APIRouter(prefix="/api", tags=["gamification"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
Locale = Literal["vi", "en"]


def _service(session: Session, curriculum: CurriculumService) -> GamificationService:
    return GamificationService(session, curriculum)


@router.get(
    "/learners/{learner_id}/gamification",
    response_model=GamificationRead,
)
def read_gamification(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "en",
) -> GamificationRead:
    return _service(session, curriculum).gamification(learner_id, locale)


@router.post(
    "/learners/{learner_id}/cultivation/breakthrough",
    response_model=CultivationRead,
)
def cultivation_breakthrough(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "en",
) -> CultivationRead:
    return _service(session, curriculum).break_through(learner_id, locale)


@router.get("/learners/{learner_id}/quests", response_model=list[QuestRead])
def read_quests(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> list[QuestRead]:
    return _service(session, curriculum).quests(learner_id)


@router.get("/learners/{learner_id}/progress", response_model=LearnerProgressRead)
def read_progress(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> LearnerProgressRead:
    return _service(session, curriculum).progress(learner_id)


@router.post(
    "/learners/{learner_id}/lessons/{lesson_id}/complete",
    response_model=LessonCompletionRead,
)
def complete_lesson(
    learner_id: str,
    lesson_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> LessonCompletionRead:
    return _service(session, curriculum).complete_lesson(learner_id, lesson_id)


@router.get("/badges", response_model=list[BadgeRead])
def list_badges(
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> list[BadgeRead]:
    return _service(session, curriculum).badges()
