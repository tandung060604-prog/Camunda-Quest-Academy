"""Read-only aggregate queries for the local administrator dashboard."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domains.assessments.models import LabAttempt, QuizAttempt
from app.domains.auth.models import AuthAccount
from app.domains.certificates.models import Certificate
from app.domains.practice.models import PracticeDayProgress
from app.domains.profiles.models import (
    ActivityEvent,
    LearnerProfile,
    LearnerStats,
    LessonProgress,
)


class AdminRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def profiles(self) -> list[LearnerProfile]:
        return list(
            self.session.scalars(
                select(LearnerProfile).order_by(LearnerProfile.display_name)
            )
        )

    def account(self, learner_id: str) -> AuthAccount | None:
        return self.session.scalar(
            select(AuthAccount).where(AuthAccount.learner_id == learner_id)
        )

    def stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)

    def completed_lessons(self, learner_id: str) -> int:
        return int(
            self.session.scalar(
                select(func.count()).select_from(LessonProgress).where(
                    LessonProgress.learner_id == learner_id,
                    LessonProgress.status == "completed",
                )
            )
            or 0
        )

    def quiz_counts(self, learner_id: str) -> tuple[int, int]:
        attempts = int(
            self.session.scalar(
                select(func.count()).select_from(QuizAttempt).where(
                    QuizAttempt.learner_id == learner_id
                )
            )
            or 0
        )
        passed = int(
            self.session.scalar(
                select(func.count()).select_from(QuizAttempt).where(
                    QuizAttempt.learner_id == learner_id,
                    QuizAttempt.passed.is_(True),
                )
            )
            or 0
        )
        return attempts, passed

    def lab_counts(self, learner_id: str) -> tuple[int, int]:
        attempts = int(
            self.session.scalar(
                select(func.count()).select_from(LabAttempt).where(
                    LabAttempt.learner_id == learner_id
                )
            )
            or 0
        )
        passed = int(
            self.session.scalar(
                select(func.count()).select_from(LabAttempt).where(
                    LabAttempt.learner_id == learner_id,
                    LabAttempt.passed.is_(True),
                )
            )
            or 0
        )
        return attempts, passed

    def last_activity_at(self, learner_id: str) -> datetime | None:
        return self.session.scalar(
            select(func.max(ActivityEvent.created_at)).where(
                ActivityEvent.learner_id == learner_id
            )
        )

    def account_counts(self) -> tuple[int, int]:
        total = int(
            self.session.scalar(select(func.count()).select_from(AuthAccount)) or 0
        )
        admins = int(
            self.session.scalar(
                select(func.count()).select_from(AuthAccount).where(
                    AuthAccount.role == "admin"
                )
            )
            or 0
        )
        return total, admins

    def certificate_count(self) -> int:
        return int(
            self.session.scalar(select(func.count()).select_from(Certificate)) or 0
        )

    def practice_summary(self) -> tuple[int, int, int, int]:
        counts = {
            status: int(
                self.session.scalar(
                    select(func.count()).select_from(PracticeDayProgress).where(
                        PracticeDayProgress.status == status
                    )
                )
                or 0
            )
            for status in ("submitted", "changes_requested", "passed")
        }
        average = self.session.scalar(
            select(func.avg(PracticeDayProgress.score)).where(
                PracticeDayProgress.status == "passed"
            )
        )
        return (
            counts["submitted"],
            counts["changes_requested"],
            counts["passed"],
            round(float(average or 0)),
        )

    def recent_events(self, limit: int = 12) -> list[ActivityEvent]:
        return list(
            self.session.scalars(
                select(ActivityEvent)
                .order_by(ActivityEvent.created_at.desc(), ActivityEvent.id.desc())
                .limit(limit)
            )
        )

    def profile(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)
