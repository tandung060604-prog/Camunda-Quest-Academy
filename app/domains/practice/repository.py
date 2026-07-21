"""Persistence queries for reviewed practice progress."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.practice.models import PracticeDayProgress
from app.domains.profiles.models import LearnerProfile, LearnerStats


class PracticeRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def learner(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)

    def day_progress(
        self, learner_id: str, track_id: str, day_id: str
    ) -> PracticeDayProgress | None:
        return self.session.scalar(
            select(PracticeDayProgress).where(
                PracticeDayProgress.learner_id == learner_id,
                PracticeDayProgress.track_id == track_id,
                PracticeDayProgress.day_id == day_id,
            )
        )

    def track_progress(
        self, learner_id: str, track_id: str
    ) -> list[PracticeDayProgress]:
        return list(
            self.session.scalars(
                select(PracticeDayProgress)
                .where(
                    PracticeDayProgress.learner_id == learner_id,
                    PracticeDayProgress.track_id == track_id,
                )
                .order_by(PracticeDayProgress.day_id)
            )
        )

    def submission(self, submission_id: int) -> PracticeDayProgress | None:
        return self.session.get(PracticeDayProgress, submission_id)

    def review_queue(self) -> list[tuple[PracticeDayProgress, LearnerProfile]]:
        return list(
            self.session.execute(
                select(PracticeDayProgress, LearnerProfile)
                .join(
                    LearnerProfile,
                    LearnerProfile.id == PracticeDayProgress.learner_id,
                )
                .order_by(
                    PracticeDayProgress.status != "submitted",
                    PracticeDayProgress.submitted_at,
                )
            ).tuples()
        )

    def award_exists(
        self, learner_id: str, source_id: str, award_key: str
    ) -> bool:
        return (
            self.session.scalar(
                select(XpAward.id).where(
                    XpAward.learner_id == learner_id,
                    XpAward.source_type == "practice",
                    XpAward.source_id == source_id,
                    XpAward.award_key == award_key,
                )
            )
            is not None
        )
