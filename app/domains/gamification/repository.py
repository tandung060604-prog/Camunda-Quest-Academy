"""Gamification and progression persistence queries."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.assessments.models import LabAttempt, QuizAttempt, XpAward
from app.domains.auth.models import AuthAccount
from app.domains.profiles.models import (
    ActivityEvent,
    Badge,
    LearnerBadge,
    LearnerProfile,
    LearnerStats,
    LessonProgress,
)


class GamificationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def learner(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def is_admin_learner(self, learner_id: str) -> bool:
        return (
            self.session.scalar(
                select(AuthAccount.id).where(
                    AuthAccount.learner_id == learner_id,
                    AuthAccount.role == "admin",
                )
            )
            is not None
        )

    def stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)

    def lesson_progress(self, learner_id: str, lesson_id: str) -> LessonProgress | None:
        return self.session.scalar(
            select(LessonProgress).where(
                LessonProgress.learner_id == learner_id,
                LessonProgress.lesson_id == lesson_id,
            )
        )

    def all_lesson_progress(self, learner_id: str) -> list[LessonProgress]:
        return list(
            self.session.scalars(
                select(LessonProgress).where(LessonProgress.learner_id == learner_id)
            )
        )

    def has_passed_quiz(self, learner_id: str, quiz_id: str) -> bool:
        return (
            self.session.scalar(
                select(QuizAttempt.id).where(
                    QuizAttempt.learner_id == learner_id,
                    QuizAttempt.quiz_id == quiz_id,
                    QuizAttempt.passed.is_(True),
                )
            )
            is not None
        )

    def has_passed_lab(self, learner_id: str, lab_id: str) -> bool:
        return (
            self.session.scalar(
                select(LabAttempt.id).where(
                    LabAttempt.learner_id == learner_id,
                    LabAttempt.lab_id == lab_id,
                    LabAttempt.passed.is_(True),
                )
            )
            is not None
        )

    def badges(self) -> list[Badge]:
        return list(self.session.scalars(select(Badge).order_by(Badge.title)))

    def learner_badges(self, learner_id: str) -> list[LearnerBadge]:
        return list(
            self.session.scalars(
                select(LearnerBadge).where(LearnerBadge.learner_id == learner_id)
            )
        )

    def activities(self, learner_id: str) -> list[ActivityEvent]:
        return list(
            self.session.scalars(
                select(ActivityEvent).where(ActivityEvent.learner_id == learner_id)
            )
        )

    def quiz_attempts(self, learner_id: str) -> list[QuizAttempt]:
        return list(
            self.session.scalars(
                select(QuizAttempt).where(QuizAttempt.learner_id == learner_id)
            )
        )

    def xp_awards(self, learner_id: str) -> list[XpAward]:
        return list(
            self.session.scalars(
                select(XpAward).where(XpAward.learner_id == learner_id)
            )
        )

    def award_exists(
        self,
        learner_id: str,
        source_type: str,
        source_id: str,
        award_key: str,
    ) -> bool:
        return (
            self.session.scalar(
                select(XpAward.id).where(
                    XpAward.learner_id == learner_id,
                    XpAward.source_type == source_type,
                    XpAward.source_id == source_id,
                    XpAward.award_key == award_key,
                )
            )
            is not None
        )
