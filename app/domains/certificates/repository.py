"""Persistence queries for final assessment and certificate eligibility."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domains.assessments.models import LabAttempt, QuizAttempt
from app.domains.certificates.models import (
    BossChallengeAttempt,
    Certificate,
    FinalAssessmentAttempt,
)
from app.domains.profiles.models import LearnerProfile, LessonProgress
from app.domains.practice.models import PracticeDayProgress


class CertificateRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def learner(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def final_attempt_number(self, learner_id: str) -> int:
        count = self.session.scalar(
            select(func.count(FinalAssessmentAttempt.id)).where(
                FinalAssessmentAttempt.learner_id == learner_id
            )
        )
        return int(count or 0) + 1

    def final_attempts(self, learner_id: str) -> list[FinalAssessmentAttempt]:
        return list(
            self.session.scalars(
                select(FinalAssessmentAttempt)
                .where(FinalAssessmentAttempt.learner_id == learner_id)
                .order_by(FinalAssessmentAttempt.attempt_number)
            )
        )

    def boss_attempt_number(self, learner_id: str, challenge_id: str) -> int:
        count = self.session.scalar(
            select(func.count(BossChallengeAttempt.id)).where(
                BossChallengeAttempt.learner_id == learner_id,
                BossChallengeAttempt.challenge_id == challenge_id,
            )
        )
        return int(count or 0) + 1

    def boss_attempts(
        self, learner_id: str, challenge_id: str | None = None
    ) -> list[BossChallengeAttempt]:
        query = select(BossChallengeAttempt).where(
            BossChallengeAttempt.learner_id == learner_id
        )
        if challenge_id is not None:
            query = query.where(BossChallengeAttempt.challenge_id == challenge_id)
        return list(
            self.session.scalars(
                query.order_by(
                    BossChallengeAttempt.challenge_id,
                    BossChallengeAttempt.attempt_number,
                )
            )
        )

    def lesson_completed(self, learner_id: str, lesson_id: str) -> bool:
        return (
            self.session.scalar(
                select(LessonProgress.id).where(
                    LessonProgress.learner_id == learner_id,
                    LessonProgress.lesson_id == lesson_id,
                    LessonProgress.status == "completed",
                )
            )
            is not None
        )

    def quiz_best_score(self, learner_id: str, quiz_id: str) -> int:
        score = self.session.scalar(
            select(func.max(QuizAttempt.score)).where(
                QuizAttempt.learner_id == learner_id,
                QuizAttempt.quiz_id == quiz_id,
            )
        )
        return int(score or 0)

    def lab_passed(self, learner_id: str, lab_id: str) -> bool:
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

    def practice_progress(self, learner_id: str) -> list[PracticeDayProgress]:
        return list(
            self.session.scalars(
                select(PracticeDayProgress)
                .where(
                    PracticeDayProgress.learner_id == learner_id,
                    PracticeDayProgress.track_id == "camunda-7-14-day",
                )
                .order_by(PracticeDayProgress.day_id)
            )
        )

    def certificate_for_learner(self, learner_id: str) -> Certificate | None:
        return self.session.scalar(
            select(Certificate).where(Certificate.learner_id == learner_id)
        )

    def certificate_by_code(self, certificate_code: str) -> Certificate | None:
        return self.session.scalar(
            select(Certificate).where(Certificate.certificate_code == certificate_code)
        )
