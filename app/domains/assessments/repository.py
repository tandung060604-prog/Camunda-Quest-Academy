"""Persistence queries for assessment attempts and awards."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domains.assessments.models import (
    LabAttempt,
    LabHintUsage,
    QuizAttempt,
    XpAward,
)
from app.domains.profiles.models import LearnerProfile, LearnerStats, LessonProgress


class AssessmentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def learner(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)

    def quiz_attempt_number(self, learner_id: str, quiz_id: str) -> int:
        count = self.session.scalar(
            select(func.count(QuizAttempt.id)).where(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.quiz_id == quiz_id,
            )
        )
        return int(count or 0) + 1

    def lab_attempt_number(self, learner_id: str, lab_id: str) -> int:
        count = self.session.scalar(
            select(func.count(LabAttempt.id)).where(
                LabAttempt.learner_id == learner_id,
                LabAttempt.lab_id == lab_id,
            )
        )
        return int(count or 0) + 1

    def quiz_attempts(self, learner_id: str, quiz_id: str) -> list[QuizAttempt]:
        return list(
            self.session.scalars(
                select(QuizAttempt)
                .where(
                    QuizAttempt.learner_id == learner_id, QuizAttempt.quiz_id == quiz_id
                )
                .order_by(QuizAttempt.attempt_number)
            )
        )

    def lab_attempts(self, learner_id: str, lab_id: str) -> list[LabAttempt]:
        return list(
            self.session.scalars(
                select(LabAttempt)
                .where(LabAttempt.learner_id == learner_id, LabAttempt.lab_id == lab_id)
                .order_by(LabAttempt.attempt_number)
            )
        )

    def progress(self, learner_id: str, lesson_id: str) -> LessonProgress | None:
        return self.session.scalar(
            select(LessonProgress).where(
                LessonProgress.learner_id == learner_id,
                LessonProgress.lesson_id == lesson_id,
            )
        )

    def award_exists(
        self, learner_id: str, source_type: str, source_id: str, award_key: str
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

    def hint_count(self, learner_id: str, lab_id: str) -> int:
        count = self.session.scalar(
            select(func.count(LabHintUsage.id)).where(
                LabHintUsage.learner_id == learner_id,
                LabHintUsage.lab_id == lab_id,
            )
        )
        return int(count or 0)

    def hint(
        self, learner_id: str, lab_id: str, hint_number: int
    ) -> LabHintUsage | None:
        return self.session.scalar(
            select(LabHintUsage).where(
                LabHintUsage.learner_id == learner_id,
                LabHintUsage.lab_id == lab_id,
                LabHintUsage.hint_number == hint_number,
            )
        )
