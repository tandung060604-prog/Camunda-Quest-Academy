"""Backend-authoritative boss challenge scoring and XP."""

import json

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.certificates.catalog import BOSS_CHALLENGES
from app.domains.certificates.errors import (
    BossChallengeSubmissionError,
    CertificatePersistenceError,
)
from app.domains.certificates.models import BossChallengeAttempt
from app.domains.certificates.repository import CertificateRepository
from app.domains.certificates.schemas import (
    BossChallengeAttemptRead,
    BossChallengeListRead,
    BossChallengeRead,
    FinalAssessmentSubmission,
    FinalFeedbackRead,
    FinalOptionRead,
    FinalQuestionRead,
)
from app.domains.curriculum.errors import CurriculumNotFoundError
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.service import GamificationService
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import ActivityEvent, LearnerStats

BOSS_XP = 300
TITLES = {
    "boss-routing": "Gateway Guardian Boss",
    "boss-automation": "Automation Boundary Boss",
    "boss-operations": "Operations Readiness Boss",
}


class BossChallengeService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.session = session
        self.curriculum = curriculum
        self.repository = CertificateRepository(session)

    def read(self, learner_id: str) -> BossChallengeListRead:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)
        attempts = self.repository.boss_attempts(learner_id)
        return BossChallengeListRead(
            learner_id=learner_id,
            challenges=[
                BossChallengeRead(
                    id=challenge_id,
                    title=TITLES[challenge_id],
                    questions=[
                        FinalQuestionRead(
                            id=item.id,
                            prompt=item.prompt,
                            options=[
                                FinalOptionRead(id=option.id, text=option.text)
                                for option in item.options
                            ],
                        )
                        for item in questions
                    ],
                    best_score=max(
                        (
                            item.score
                            for item in attempts
                            if item.challenge_id == challenge_id
                        ),
                        default=0,
                    ),
                    passed=any(
                        item.challenge_id == challenge_id and item.passed
                        for item in attempts
                    ),
                )
                for challenge_id, questions in BOSS_CHALLENGES.items()
            ],
        )

    def submit(
        self,
        learner_id: str,
        challenge_id: str,
        payload: FinalAssessmentSubmission,
    ) -> BossChallengeAttemptRead:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)
        questions = BOSS_CHALLENGES.get(challenge_id)
        if questions is None:
            raise CurriculumNotFoundError("boss challenge", challenge_id)
        question_ids = {item.id for item in questions}
        if set(payload.answers) != question_ids:
            raise BossChallengeSubmissionError(
                "Answers must contain every boss question exactly once.",
                {"missing": sorted(question_ids - set(payload.answers))},
            )
        feedback = []
        for item in questions:
            answer = payload.answers[item.id]
            if answer not in {option.id for option in item.options}:
                raise BossChallengeSubmissionError(
                    "An answer does not match an available option.",
                    {"question_id": item.id},
                )
            feedback.append(
                FinalFeedbackRead(
                    question_id=item.id,
                    correct=answer == item.correct_answer,
                    correct_answer=item.correct_answer,
                    explanation=item.explanation,
                )
            )
        score = sum(item.correct for item in feedback) * 20
        passed = score >= 80
        xp_awarded = self._award_xp(learner_id, challenge_id) if passed else 0
        attempt = BossChallengeAttempt(
            learner_id=learner_id,
            challenge_id=challenge_id,
            attempt_number=self.repository.boss_attempt_number(
                learner_id, challenge_id
            ),
            score=score,
            passed=passed,
            answer_payload=json.dumps(payload.answers, sort_keys=True),
            feedback_payload=json.dumps(
                [item.model_dump() for item in feedback], sort_keys=True
            ),
            xp_awarded=xp_awarded,
        )
        self.session.add(attempt)
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type="boss_challenge_submitted",
                payload_json=json.dumps(
                    {"challenge_id": challenge_id, "score": score, "passed": passed}
                ),
            )
        )
        GamificationService(self.session, self.curriculum).record_meaningful_action(
            learner_id
        )
        self._commit()
        best_score = max(
            item.score
            for item in self.repository.boss_attempts(learner_id, challenge_id)
        )
        return BossChallengeAttemptRead(
            challenge_id=challenge_id,
            attempt_number=attempt.attempt_number,
            score=score,
            passed=passed,
            feedback=feedback,
            xp_awarded=xp_awarded,
            best_score=best_score,
        )

    def _award_xp(self, learner_id: str, challenge_id: str) -> int:
        exists = self.session.scalar(
            select(XpAward.id).where(
                XpAward.learner_id == learner_id,
                XpAward.source_type == "boss_challenge",
                XpAward.source_id == challenge_id,
                XpAward.award_key == "completion",
            )
        )
        if exists is not None:
            return 0
        self.session.add(
            XpAward(
                learner_id=learner_id,
                source_type="boss_challenge",
                source_id=challenge_id,
                award_key="completion",
                amount=BOSS_XP,
            )
        )
        stats = self.session.get(LearnerStats, learner_id)
        if stats is None:
            raise ProfileNotFoundError(learner_id)
        stats.total_xp += BOSS_XP
        return BOSS_XP

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise CertificatePersistenceError() from error
