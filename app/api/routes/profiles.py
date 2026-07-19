"""Learner profile JSON endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.profiles.schemas import (
    LearnerProfileCreate,
    LearnerProfileRead,
    LearnerProfileUpdate,
)
from app.domains.profiles.service import ProfileService

router = APIRouter(prefix="/api/profiles", tags=["profiles"])
SessionDependency = Annotated[Session, Depends(get_session)]


@router.post("", response_model=LearnerProfileRead, status_code=status.HTTP_201_CREATED)
def create_profile(
    payload: LearnerProfileCreate,
    session: SessionDependency,
) -> LearnerProfileRead:
    return LearnerProfileRead.model_validate(ProfileService(session).create(payload))


@router.get("/{learner_id}", response_model=LearnerProfileRead)
def read_profile(learner_id: str, session: SessionDependency) -> LearnerProfileRead:
    return LearnerProfileRead.model_validate(ProfileService(session).get(learner_id))


@router.patch("/{learner_id}", response_model=LearnerProfileRead)
def update_profile(
    learner_id: str,
    payload: LearnerProfileUpdate,
    session: SessionDependency,
) -> LearnerProfileRead:
    profile = ProfileService(session).update(learner_id, payload)
    return LearnerProfileRead.model_validate(profile)
