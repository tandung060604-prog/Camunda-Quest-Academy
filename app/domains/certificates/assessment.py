"""Backend-scored final assessment with immutable attempt history."""

import json

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.certificates.catalog import QUESTIONS
from app.domains.certificates.eligibility import EligibilityService
from app.domains.certificates.errors import (
    CertificatePersistenceError,
    FinalAssessmentSubmissionError,
)
from app.domains.certificates.models import FinalAssessmentAttempt
from app.domains.certificates.repository import CertificateRepository
from app.domains.certificates.schemas import (
    EligibilityRead,
    FinalAssessmentAttemptRead,
    FinalAssessmentSubmission,
    FinalFeedbackRead,
)
from app.domains.curriculum.service import CurriculumService
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import ActivityEvent


class FinalAssessmentService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.session = session
        self.curriculum = curriculum
        self.repository = CertificateRepository(session)

    def read(self, learner_id: str) -> EligibilityRead:
        return EligibilityService(self.repository, self.curriculum).calculate(
            learner_id
        )

    def submit(
        self, learner_id: str, payload: FinalAssessmentSubmission
    ) -> FinalAssessmentAttemptRead:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)
        question_ids = {question.id for question in QUESTIONS}
        if set(payload.answers) != question_ids:
            raise FinalAssessmentSubmissionError(
                "Answers must contain every final-assessment question exactly once.",
                {
                    "missing": sorted(question_ids - set(payload.answers)),
                    "unexpected": sorted(set(payload.answers) - question_ids),
                },
            )
        feedback = []
        for question in QUESTIONS:
            option_ids = {option.id for option in question.options}
            answer = payload.answers[question.id]
            if answer not in option_ids:
                raise FinalAssessmentSubmissionError(
                    "An answer does not match an available option.",
                    {"question_id": question.id},
                )
            feedback.append(
                FinalFeedbackRead(
                    question_id=question.id,
                    correct=answer == question.correct_answer,
                    correct_answer=question.correct_answer,
                    explanation=question.explanation,
                )
            )
        score = sum(item.correct for item in feedback) * 10
        attempt = FinalAssessmentAttempt(
            learner_id=learner_id,
            attempt_number=self.repository.final_attempt_number(learner_id),
            score=score,
            passed=score >= 80,
            answer_payload=json.dumps(payload.answers, sort_keys=True),
            feedback_payload=json.dumps(
                [item.model_dump() for item in feedback], sort_keys=True
            ),
        )
        self.session.add(attempt)
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type="final_assessment_submitted",
                payload_json=json.dumps({"score": score, "passed": score >= 80}),
            )
        )
        self._commit()
        best_score = max(
            item.score for item in self.repository.final_attempts(learner_id)
        )
        return FinalAssessmentAttemptRead(
            attempt_id=attempt.id,
            attempt_number=attempt.attempt_number,
            score=score,
            passed=attempt.passed,
            feedback=feedback,
            best_score=best_score,
        )

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise CertificatePersistenceError() from error
        except Exception:
            self.session.rollback()
            raise
