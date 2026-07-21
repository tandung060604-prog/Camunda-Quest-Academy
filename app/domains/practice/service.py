"""Backend-authoritative practice submission, review, and XP rules."""

import json
from typing import Literal, cast

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.service import GamificationService
from app.domains.practice.content import (
    TRACK_ID,
    PracticeDayDefinition,
    PracticeTrackDefinition,
    get_practice_track,
)
from app.domains.practice.errors import (
    PracticeNotFoundError,
    PracticePersistenceError,
    PracticeSubmissionError,
    PracticeSubmissionNotFoundError,
)
from app.domains.practice.models import PracticeDayProgress
from app.domains.practice.repository import PracticeRepository
from app.domains.practice.schemas import (
    PracticeDayRead,
    PracticeDayStateRead,
    PracticeReviewCreate,
    PracticeReviewResultRead,
    PracticeSubmissionCreate,
    PracticeSubmissionQueueItem,
    PracticeTrackRead,
    PracticeTrackStateRead,
)
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import ActivityEvent, utc_now

TRACK_COMPLETION_XP = 300


class PracticeService:
    def __init__(
        self,
        session: Session,
        curriculum: CurriculumService,
        track: PracticeTrackDefinition | None = None,
    ) -> None:
        self.session = session
        self.curriculum = curriculum
        self.track = track or get_practice_track()
        self.repository = PracticeRepository(session)

    def public_track(self) -> PracticeTrackRead:
        return PracticeTrackRead(
            id=self.track.metadata.id,
            title=self.track.metadata.title,
            description=self.track.metadata.description,
            days=[self._day_read(day) for day in self.track.days],
        )

    def learner_track(self, learner_id: str) -> PracticeTrackStateRead:
        self._require_learner(learner_id)
        progress_by_day = {
            item.day_id: item
            for item in self.repository.track_progress(learner_id, TRACK_ID)
        }
        states: list[PracticeDayStateRead] = []
        previous_passed = True
        for day in self.track.days:
            progress = progress_by_day.get(day.metadata.id)
            states.append(self._day_state(day, progress, previous_passed))
            previous_passed = progress is not None and progress.status == "passed"
        passed = [item for item in states if item.status == "passed"]
        scores = [item.score for item in passed if item.score is not None]
        next_day = next(
            (
                item.id
                for item in states
                if item.available and item.status != "passed"
            ),
            None,
        )
        return PracticeTrackStateRead(
            learner_id=learner_id,
            track_id=TRACK_ID,
            title=self.track.metadata.title,
            description=self.track.metadata.description,
            passed_days=len(passed),
            total_days=len(states),
            progress_percent=round(len(passed) * 100 / len(states)),
            average_score=round(sum(scores) / len(scores)) if scores else 0,
            completed=len(passed) == len(states),
            next_day_id=next_day,
            days=states,
        )

    def submit(
        self,
        learner_id: str,
        day_id: str,
        payload: PracticeSubmissionCreate,
    ) -> PracticeDayStateRead:
        self._require_learner(learner_id)
        day = self._require_day(day_id)
        if day.metadata.prerequisite_day:
            prerequisite = self.repository.day_progress(
                learner_id, TRACK_ID, day.metadata.prerequisite_day
            )
            if prerequisite is None or prerequisite.status != "passed":
                raise PracticeSubmissionError(
                    "The previous practice day must be reviewed as passed first.",
                    {"prerequisite_day": day.metadata.prerequisite_day},
                    status_code=409,
                )
        progress = self.repository.day_progress(learner_id, TRACK_ID, day_id)
        if progress is not None and progress.status == "passed":
            raise PracticeSubmissionError(
                "A passed practice day cannot be resubmitted.",
                {"day_id": day_id},
                status_code=409,
            )
        now = utc_now()
        submission_json = payload.model_dump_json()
        if progress is None:
            progress = PracticeDayProgress(
                learner_id=learner_id,
                track_id=TRACK_ID,
                day_id=day_id,
                status="submitted",
                submission_payload=submission_json,
                submitted_at=now,
                updated_at=now,
            )
            self.session.add(progress)
        else:
            progress.status = "submitted"
            progress.score = None
            progress.submission_payload = submission_json
            progress.review_feedback = None
            progress.reviewed_by = None
            progress.submitted_at = now
            progress.reviewed_at = None
            progress.updated_at = now
        self._record_activity(
            learner_id,
            "practice_day_submitted",
            {"track_id": TRACK_ID, "day_id": day_id},
        )
        GamificationService(self.session, self.curriculum).record_meaningful_action(
            learner_id
        )
        self._commit()
        return self._day_state(day, progress, True)

    def review(
        self,
        submission_id: int,
        reviewer_account_id: str,
        payload: PracticeReviewCreate,
    ) -> PracticeReviewResultRead:
        progress = self.repository.submission(submission_id)
        if progress is None:
            raise PracticeSubmissionNotFoundError(submission_id)
        if progress.status == "passed" and payload.decision != "passed":
            raise PracticeSubmissionError(
                "A passed practice day cannot be moved back to changes requested.",
                {"submission_id": submission_id},
                status_code=409,
            )
        now = utc_now()
        progress.status = payload.decision
        progress.score = payload.score
        progress.review_feedback = payload.feedback
        progress.reviewed_by = reviewer_account_id
        progress.reviewed_at = now
        progress.updated_at = now

        xp_awarded = 0
        completion_xp = 0
        if payload.decision == "passed":
            if progress.passed_at is None:
                progress.passed_at = now
            day = self._require_day(progress.day_id)
            xp_awarded = self._award_once(
                progress.learner_id,
                progress.day_id,
                "passed",
                day.metadata.xp_reward,
            )
            passed_day_ids = {
                item.day_id
                for item in self.repository.track_progress(
                    progress.learner_id, TRACK_ID
                )
                if item.status == "passed"
            }
            passed_day_ids.add(progress.day_id)
            if len(passed_day_ids) == len(self.track.days):
                completion_xp = self._award_once(
                    progress.learner_id,
                    TRACK_ID,
                    "completion",
                    TRACK_COMPLETION_XP,
                )

        stats = self.repository.stats(progress.learner_id)
        if stats is None:
            raise PracticePersistenceError()
        stats.total_xp += xp_awarded + completion_xp
        self._record_activity(
            progress.learner_id,
            "practice_day_reviewed",
            {
                "track_id": TRACK_ID,
                "day_id": progress.day_id,
                "status": progress.status,
                "score": progress.score,
                "xp_awarded": xp_awarded + completion_xp,
            },
        )
        GamificationService(self.session, self.curriculum).record_meaningful_action(
            progress.learner_id
        )
        self._commit()
        return PracticeReviewResultRead(
            submission_id=progress.id,
            learner_id=progress.learner_id,
            day_id=progress.day_id,
            status=progress.status,
            score=payload.score,
            feedback=payload.feedback,
            xp_awarded=xp_awarded,
            track_completion_xp_awarded=completion_xp,
            reviewed_at=now,
        )

    def review_queue(self) -> list[PracticeSubmissionQueueItem]:
        result: list[PracticeSubmissionQueueItem] = []
        for progress, learner in self.repository.review_queue():
            submission = PracticeSubmissionCreate.model_validate_json(
                progress.submission_payload
            )
            day = self._require_day(progress.day_id)
            result.append(
                PracticeSubmissionQueueItem(
                    submission_id=progress.id,
                    learner_id=progress.learner_id,
                    learner_name=learner.display_name,
                    day_id=progress.day_id,
                    day_title=day.metadata.title,
                    status=progress.status,
                    score=progress.score,
                    summary=submission.summary,
                    evidence_references=submission.evidence_references,
                    submitted_at=progress.submitted_at,
                    review_feedback=progress.review_feedback,
                )
            )
        return result

    def _day_state(
        self,
        day: PracticeDayDefinition,
        progress: PracticeDayProgress | None,
        available: bool,
    ) -> PracticeDayStateRead:
        submission = (
            PracticeSubmissionCreate.model_validate_json(progress.submission_payload)
            if progress
            else None
        )
        return PracticeDayStateRead(
            **self._day_read(day).model_dump(),
            submission_id=progress.id if progress else None,
            status=cast(
                Literal[
                    "not_started", "submitted", "changes_requested", "passed"
                ],
                progress.status if progress else "not_started",
            ),
            score=progress.score if progress else None,
            review_feedback=progress.review_feedback if progress else None,
            available=available,
            evidence_references=(submission.evidence_references if submission else []),
            summary=submission.summary if submission else None,
            submitted_at=progress.submitted_at if progress else None,
            reviewed_at=progress.reviewed_at if progress else None,
            passed_at=progress.passed_at if progress else None,
        )

    @staticmethod
    def _day_read(day: PracticeDayDefinition) -> PracticeDayRead:
        return PracticeDayRead(
            **day.metadata.model_dump(),
            content_html=day.content_html,
        )

    def _require_day(self, day_id: str) -> PracticeDayDefinition:
        day = self.track.day(day_id)
        if day is None:
            raise PracticeNotFoundError(day_id)
        return day

    def _require_learner(self, learner_id: str) -> None:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)

    def _award_once(
        self, learner_id: str, source_id: str, award_key: str, amount: int
    ) -> int:
        if self.repository.award_exists(learner_id, source_id, award_key):
            return 0
        self.session.add(
            XpAward(
                learner_id=learner_id,
                source_type="practice",
                source_id=source_id,
                award_key=award_key,
                amount=amount,
            )
        )
        self.session.flush()
        return amount

    def _record_activity(
        self, learner_id: str, event_type: str, payload: dict[str, object]
    ) -> None:
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type=event_type,
                payload_json=json.dumps(payload, sort_keys=True),
            )
        )

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise PracticePersistenceError() from error
        except Exception:
            self.session.rollback()
            raise
