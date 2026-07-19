"""Purely calculated weighted course-completion eligibility."""

from app.domains.capstone.service import CapstoneService
from app.domains.certificates.repository import CertificateRepository
from app.domains.certificates.schemas import (
    AssessmentComponentRead,
    EligibilityRead,
    EligibilityRequirementRead,
    FinalAttemptSummaryRead,
    FinalOptionRead,
    FinalQuestionRead,
)
from app.domains.certificates.catalog import BOSS_CHALLENGES, QUESTIONS
from app.domains.curriculum.service import CurriculumService
from app.domains.profiles.errors import ProfileNotFoundError

WEIGHTS = {
    "quizzes": 20,
    "labs": 30,
    "boss_challenges": 20,
    "final_assessment": 10,
    "capstone": 20,
}


def classification_for_score(score: int) -> str | None:
    if score < 80:
        return None
    if score <= 84:
        return "Completed"
    if score <= 89:
        return "Proficient"
    if score <= 94:
        return "Advanced"
    return "Outstanding"


class EligibilityService:
    def __init__(
        self,
        repository: CertificateRepository,
        curriculum: CurriculumService,
    ) -> None:
        self.repository = repository
        self.curriculum = curriculum

    def calculate(self, learner_id: str) -> EligibilityRead:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)
        lesson_ids = [
            item.metadata.id
            for item in self.curriculum.catalog.lessons.values()
            if item.metadata.required
        ]
        quiz_ids = list(self.curriculum.catalog.quizzes)
        lab_ids = [
            item.metadata.id
            for item in self.curriculum.catalog.labs.values()
            if item.metadata.required
        ]
        completed_lessons = sum(
            self.repository.lesson_completed(learner_id, item) for item in lesson_ids
        )
        quiz_scores = [
            self.repository.quiz_best_score(learner_id, item) for item in quiz_ids
        ]
        quiz_score = round(sum(quiz_scores) / len(quiz_scores)) if quiz_scores else 0
        passed_labs = sum(
            self.repository.lab_passed(learner_id, item) for item in lab_ids
        )
        lab_score = round(passed_labs * 100 / len(lab_ids)) if lab_ids else 0
        attempts = self.repository.final_attempts(learner_id)
        final_score = max((attempt.score for attempt in attempts), default=0)
        boss_attempts = self.repository.boss_attempts(learner_id)
        boss_score = round(
            sum(
                max(
                    (
                        attempt.score
                        for attempt in boss_attempts
                        if attempt.challenge_id == challenge_id
                    ),
                    default=0,
                )
                for challenge_id in BOSS_CHALLENGES
            )
            / len(BOSS_CHALLENGES)
        )
        capstone = CapstoneService(self.repository.session, self.curriculum).read(
            learner_id
        )
        raw_scores = {
            "quizzes": quiz_score,
            "labs": lab_score,
            "boss_challenges": boss_score,
            "final_assessment": final_score,
            "capstone": capstone.total_score,
        }
        labels = {
            "quizzes": "Quiz average",
            "labs": "Required labs",
            "boss_challenges": "Boss challenges",
            "final_assessment": "Final assessment",
            "capstone": "Capstone",
        }
        components = [
            AssessmentComponentRead(
                id=identifier,
                label=labels[identifier],
                raw_score=raw_scores[identifier],
                weight=weight,
                weighted_points=round(raw_scores[identifier] * weight / 100),
            )
            for identifier, weight in WEIGHTS.items()
        ]
        weighted_score = sum(item.weighted_points for item in components)
        lesson_percent = (
            round(completed_lessons * 100 / len(lesson_ids)) if lesson_ids else 0
        )
        requirements = [
            EligibilityRequirementRead(
                id="required-lessons",
                label="Required lessons",
                passed=lesson_percent == 100,
                actual=f"{lesson_percent}%",
                required="100%",
            ),
            EligibilityRequirementRead(
                id="quiz-average",
                label="Quiz average",
                passed=quiz_score >= 80,
                actual=f"{quiz_score}%",
                required=">= 80%",
            ),
            EligibilityRequirementRead(
                id="required-labs",
                label="Required labs",
                passed=passed_labs == len(lab_ids) and bool(lab_ids),
                actual=f"{passed_labs}/{len(lab_ids)}",
                required=f"{len(lab_ids)}/{len(lab_ids)}",
            ),
            EligibilityRequirementRead(
                id="final-assessment",
                label="Final assessment",
                passed=final_score >= 80,
                actual=f"{final_score}%",
                required=">= 80%",
            ),
            EligibilityRequirementRead(
                id="capstone",
                label="Capstone",
                passed=capstone.completed and capstone.total_score >= 80,
                actual=f"{capstone.total_score}%",
                required=">= 80% and mandatory checks",
            ),
            EligibilityRequirementRead(
                id="weighted-score",
                label="Weighted final score",
                passed=weighted_score >= 80,
                actual=f"{weighted_score}%",
                required=">= 80%",
            ),
        ]
        blockers = [item.id for item in requirements if not item.passed]
        return EligibilityRead(
            learner_id=learner_id,
            questions=[
                FinalQuestionRead(
                    id=question.id,
                    prompt=question.prompt,
                    options=[
                        FinalOptionRead(id=option.id, text=option.text)
                        for option in question.options
                    ],
                )
                for question in QUESTIONS
            ],
            attempts=[
                FinalAttemptSummaryRead(
                    attempt_number=attempt.attempt_number,
                    score=attempt.score,
                    passed=attempt.passed,
                    completed_at=attempt.completed_at,
                )
                for attempt in attempts
            ],
            components=components,
            requirements=requirements,
            final_score=weighted_score,
            classification=classification_for_score(weighted_score),
            eligible=not blockers,
            blockers=blockers,
        )
