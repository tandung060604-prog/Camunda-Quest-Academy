"""Learner profile business rules and transaction boundaries."""

import json
from uuid import uuid4

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.profiles.errors import (
    ProfileConflictError,
    ProfileNotFoundError,
    ProfilePersistenceError,
    ProfileValidationError,
)
from app.domains.profiles.models import (
    ActivityEvent,
    LearnerProfile,
    LearnerStats,
    utc_now,
)
from app.domains.profiles.repository import ProfileRepository
from app.domains.profiles.schemas import (
    LearnerDashboardRead,
    LearnerProfileCreate,
    LearnerProfileRead,
    LearnerProfileUpdate,
    LearnerStatsRead,
)

ALLOWED_AVATARS = frozenset(
    {
        "process-explorer",
        "bpmn-apprentice",
        "workflow-builder",
    }
)


def _normalize_display_name(value: str) -> str:
    normalized = " ".join(value.split())
    if not normalized:
        raise ProfileValidationError("Display name is required.")
    if len(normalized) > 80:
        raise ProfileValidationError("Display name must be at most 80 characters.")
    return normalized


def _normalize_email(value: str | None) -> str | None:
    if value is None or not value.strip():
        return None
    normalized = value.strip().lower()
    local_part, separator, domain = normalized.partition("@")
    if (
        not separator
        or not local_part
        or not domain
        or "@" in domain
        or "." not in domain
    ):
        raise ProfileValidationError("Email address is invalid.")
    return normalized


def _normalize_avatar(value: str) -> str:
    normalized = value.strip().lower()
    if normalized not in ALLOWED_AVATARS:
        raise ProfileValidationError(
            "Avatar is not supported.",
            {"allowed": sorted(ALLOWED_AVATARS)},
        )
    return normalized


class ProfileService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = ProfileRepository(session)

    def create(self, payload: LearnerProfileCreate) -> LearnerProfile:
        try:
            profile = self.create_pending(payload)
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise ProfileConflictError() from error
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ProfilePersistenceError() from error
        except Exception:
            self.session.rollback()
            raise
        return profile

    def create_pending(self, payload: LearnerProfileCreate) -> LearnerProfile:
        """Add a profile and its required child rows without committing.

        Account registration uses this boundary so the profile, initial stats,
        creation event, and login account share one transaction.
        """
        profile = LearnerProfile(
            id=str(uuid4()),
            display_name=_normalize_display_name(payload.display_name),
            email=_normalize_email(payload.email),
            avatar=_normalize_avatar(payload.avatar),
        )
        stats = LearnerStats(learner_id=profile.id)
        activity = ActivityEvent(
            learner_id=profile.id,
            event_type="profile_created",
            payload_json=json.dumps({"avatar": profile.avatar}),
        )
        self.repository.add_profile(profile)
        self.session.flush()
        self.repository.add_stats(stats)
        self.repository.add_activity(activity)
        return profile

    def get(self, learner_id: str) -> LearnerProfile:
        profile = self.repository.get_profile(learner_id)
        if profile is None:
            raise ProfileNotFoundError(learner_id)
        return profile

    def update(
        self,
        learner_id: str,
        payload: LearnerProfileUpdate,
    ) -> LearnerProfile:
        fields = payload.model_fields_set
        if not fields:
            raise ProfileValidationError("At least one profile field is required.")
        profile = self.get(learner_id)
        if "display_name" in fields:
            if payload.display_name is None:
                raise ProfileValidationError("Display name cannot be null.")
            profile.display_name = _normalize_display_name(payload.display_name)
        if "email" in fields:
            profile.email = _normalize_email(payload.email)
        if "avatar" in fields:
            if payload.avatar is None:
                raise ProfileValidationError("Avatar cannot be null.")
            profile.avatar = _normalize_avatar(payload.avatar)
        profile.updated_at = utc_now()
        self.repository.add_activity(
            ActivityEvent(
                learner_id=profile.id,
                event_type="profile_updated",
                payload_json=json.dumps({"fields": sorted(fields)}),
            )
        )
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise ProfileConflictError() from error
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ProfilePersistenceError() from error
        return profile

    def dashboard(self, learner_id: str) -> LearnerDashboardRead:
        profile = self.get(learner_id)
        stats = self.repository.get_stats(learner_id)
        if stats is None:
            raise ProfilePersistenceError()
        return LearnerDashboardRead(
            profile=LearnerProfileRead.model_validate(profile),
            stats=LearnerStatsRead.model_validate(stats),
        )
