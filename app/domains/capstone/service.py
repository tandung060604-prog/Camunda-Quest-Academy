"""Capstone submission, deterministic rubric, completion, and XP service."""

import json
from typing import Any

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.capstone.errors import (
    CapstoneMilestoneNotFoundError,
    CapstonePersistenceError,
    CapstoneSubmissionError,
)
from app.domains.capstone.models import CapstoneProgress
from app.domains.capstone.repository import CapstoneRepository
from app.domains.capstone.rubric import (
    MILESTONES,
    MILESTONES_BY_ID,
    MilestoneDefinition,
)
from app.domains.capstone.schemas import (
    CapstoneMilestoneRead,
    CapstoneRead,
    CapstoneSubmissionRead,
    CapstoneValidationRead,
    RubricCheckRead,
)
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.service import GamificationService
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import ActivityEvent, utc_now

CAPSTONE_XP = 1000
CAPSTONE_SOURCE_ID = "smart-lab-purchase-approval"


class CapstoneService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.session = session
        self.curriculum = curriculum
        self.repository = CapstoneRepository(session)

    def read(self, learner_id: str) -> CapstoneRead:
        self._require_learner(learner_id)
        stored = {
            item.milestone: item for item in self.repository.milestones(learner_id)
        }
        milestones = [
            self._milestone_read(definition, stored.get(definition.id))
            for definition in MILESTONES
        ]
        total_score = sum(item.score for item in milestones)
        mandatory_complete = all(item.status == "passed" for item in milestones)
        return CapstoneRead(
            learner_id=learner_id,
            milestones=milestones,
            total_score=total_score,
            mandatory_complete=mandatory_complete,
            completed=mandatory_complete and total_score >= 80,
        )

    def submit(
        self, learner_id: str, milestone_id: str, submission: dict[str, Any]
    ) -> CapstoneSubmissionRead:
        self._require_learner(learner_id)
        definition = MILESTONES_BY_ID.get(milestone_id)
        if definition is None:
            raise CapstoneMilestoneNotFoundError(milestone_id)
        try:
            model = definition.model.model_validate(submission)
        except ValidationError as error:
            issues = [
                {
                    "location": ".".join(str(part) for part in item["loc"]),
                    "message": item["msg"],
                    "type": item["type"],
                }
                for item in error.errors()
            ]
            raise CapstoneSubmissionError(
                "The milestone submission does not match its bounded schema.",
                {"milestone": milestone_id, "errors": issues},
            ) from error
        normalized = model.model_dump(mode="json")
        checks = definition.score(model)
        score = sum(check.points for check in checks)
        passed = all(check.passed for check in checks if check.required)
        progress = self.repository.milestone(learner_id, milestone_id)
        if progress is None:
            progress = CapstoneProgress(
                learner_id=learner_id,
                milestone=milestone_id,
                status="passed" if passed else "submitted",
                score=score,
                max_score=definition.max_score,
                submission_payload=json.dumps(normalized, sort_keys=True),
                feedback=json.dumps(
                    [check.model_dump() for check in checks], sort_keys=True
                ),
            )
            self.session.add(progress)
        else:
            progress.status = "passed" if passed else "submitted"
            progress.score = score
            progress.max_score = definition.max_score
            progress.submission_payload = json.dumps(normalized, sort_keys=True)
            progress.feedback = json.dumps(
                [check.model_dump() for check in checks], sort_keys=True
            )
            progress.updated_at = utc_now()

        if passed and progress.passed_at is None:
            progress.passed_at = utc_now()
            self.session.add(
                ActivityEvent(
                    learner_id=learner_id,
                    event_type="capstone_milestone_completed",
                    payload_json=json.dumps({"milestone": milestone_id}),
                )
            )
            GamificationService(self.session, self.curriculum).record_meaningful_action(
                learner_id
            )
        self._commit()
        state = self.read(learner_id)
        milestone = next(item for item in state.milestones if item.id == milestone_id)
        return CapstoneSubmissionRead(
            milestone=milestone,
            total_score=state.total_score,
            mandatory_complete=state.mandatory_complete,
            completed=state.completed,
        )

    def validate(self, learner_id: str) -> CapstoneValidationRead:
        state = self.read(learner_id)
        missing = [item.id for item in state.milestones if item.status == "not_started"]
        blocked = [
            f"{item.id}:{check.id}"
            for item in state.milestones
            for check in item.checks
            if check.required and not check.passed
        ]
        completed = not missing and not blocked and state.total_score >= 80
        xp_awarded = 0
        if completed:
            xp_awarded = self._award_completion_once(learner_id)
            stats = self.repository.stats(learner_id)
            if stats is None:
                raise CapstonePersistenceError()
            stats.total_xp += xp_awarded
            if xp_awarded:
                self.session.add(
                    ActivityEvent(
                        learner_id=learner_id,
                        event_type="capstone_completed",
                        payload_json=json.dumps(
                            {"score": state.total_score, "xp_awarded": xp_awarded}
                        ),
                    )
                )
                GamificationService(
                    self.session, self.curriculum
                ).record_meaningful_action(learner_id)
            self._commit()
        return CapstoneValidationRead(
            learner_id=learner_id,
            total_score=state.total_score,
            mandatory_complete=not missing and not blocked,
            completed=completed,
            missing_milestones=missing,
            blocked_checks=blocked,
            xp_awarded=xp_awarded,
        )

    def _award_completion_once(self, learner_id: str) -> int:
        if self.repository.award_exists(learner_id, CAPSTONE_SOURCE_ID, "completion"):
            return 0
        self.session.add(
            XpAward(
                learner_id=learner_id,
                source_type="capstone",
                source_id=CAPSTONE_SOURCE_ID,
                award_key="completion",
                amount=CAPSTONE_XP,
            )
        )
        self.session.flush()
        return CAPSTONE_XP

    def _require_learner(self, learner_id: str) -> None:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise CapstonePersistenceError() from error
        except Exception:
            self.session.rollback()
            raise

    @staticmethod
    def _milestone_read(
        definition: MilestoneDefinition,
        progress: CapstoneProgress | None,
    ) -> CapstoneMilestoneRead:
        if progress is None:
            return CapstoneMilestoneRead(
                id=definition.id,
                title=definition.title,
                max_score=definition.max_score,
                status="not_started",
                score=0,
                checks=[],
                submission=None,
                submission_example=definition.example,
                updated_at=None,
            )
        return CapstoneMilestoneRead(
            id=definition.id,
            title=definition.title,
            max_score=definition.max_score,
            status=progress.status,  # type: ignore[arg-type]
            score=progress.score,
            checks=[
                RubricCheckRead.model_validate(item)
                for item in json.loads(progress.feedback)
            ],
            submission=json.loads(progress.submission_payload),
            submission_example=definition.example,
            updated_at=progress.updated_at,
        )
