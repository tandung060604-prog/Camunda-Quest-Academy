"""Smart Lab Purchase Approval capstone APIs."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.capstone.schemas import (
    CapstoneRead,
    CapstoneSubmissionRead,
    CapstoneSubmissionRequest,
    CapstoneValidationRead,
)
from app.domains.capstone.service import CapstoneService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(prefix="/api/learners/{learner_id}/capstone", tags=["capstone"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]


def _service(session: Session, curriculum: CurriculumService) -> CapstoneService:
    return CapstoneService(session, curriculum)


@router.get("", response_model=CapstoneRead)
def read_capstone(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> CapstoneRead:
    return _service(session, curriculum).read(learner_id)


@router.post("/{milestone}/submit", response_model=CapstoneSubmissionRead)
def submit_milestone(
    learner_id: str,
    milestone: str,
    payload: CapstoneSubmissionRequest,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> CapstoneSubmissionRead:
    return _service(session, curriculum).submit(
        learner_id, milestone, payload.submission
    )


@router.post("/validate", response_model=CapstoneValidationRead)
def validate_capstone(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> CapstoneValidationRead:
    return _service(session, curriculum).validate(learner_id)
