"""Backend-authoritative quiz, lab, staged feedback, and XP rules."""

import json
from datetime import datetime

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.assessments.errors import (
    AssessmentPersistenceError,
    AssessmentValidationError,
)
from app.domains.assessments.models import (
    LabAttempt,
    LabHintUsage,
    QuizAttempt,
    XpAward,
)
from app.domains.assessments.repository import AssessmentRepository
from app.domains.assessments.schemas import (
    LabAttemptCreate,
    LabAttemptHistoryRead,
    LabAttemptRead,
    LabCheckRead,
    LabHintRead,
    QuizAttemptCreate,
    QuizAttemptHistoryRead,
    QuizAttemptRead,
    QuizFeedbackRead,
)
from app.domains.assessments.validators import (
    get_validation_profile,
    localized_lab_hint,
    localize_lab_checks,
)
from app.domains.curriculum.errors import CurriculumNotFoundError
from app.domains.curriculum.models import LocalizedQuizQuestion, QuizQuestionDefinition
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.service import GamificationService
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import (
    ActivityEvent,
    LessonProgress,
    utc_now,
)

QUIZ_QUESTION_XP = 10
QUIZ_FIRST_PASS_XP = 40
LAB_NO_HINT_BONUS_XP = 30


class AssessmentService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.session = session
        self.curriculum = curriculum
        self.repository = AssessmentRepository(session)

    def submit_quiz(
        self,
        quiz_id: str,
        payload: QuizAttemptCreate,
        locale: str = "en",
    ) -> QuizAttemptRead:
        self._require_learner(payload.learner_id)
        quiz = self.curriculum.catalog.quizzes.get(quiz_id)
        if quiz is None:
            raise CurriculumNotFoundError("quiz", quiz_id)
        GamificationService(self.session, self.curriculum).assert_lesson_unlocked(
            payload.learner_id, quiz.lesson_id
        )
        question_ids = {question.id for question in quiz.questions}
        if set(payload.answers) != question_ids:
            raise AssessmentValidationError(
                "Answers must contain every quiz question exactly once.",
                {
                    "missing": sorted(question_ids - set(payload.answers)),
                    "unexpected": sorted(set(payload.answers) - question_ids),
                },
            )
        for question in quiz.questions:
            option_ids = {option.id for option in question.options}
            if payload.answers[question.id] not in option_ids:
                raise AssessmentValidationError(
                    "An answer does not match an available option.",
                    {"question_id": question.id},
                )

        attempt_number = self.repository.quiz_attempt_number(
            payload.learner_id, quiz_id
        )
        feedback = [
            self._question_feedback(
                question,
                payload.answers[question.id],
                attempt_number,
                self.curriculum.localized_quiz_question(quiz_id, question.id, locale),
            )
            for question in quiz.questions
        ]
        correct_ids = [item.question_id for item in feedback if item.correct]
        score = round(len(correct_ids) * 100 / len(quiz.questions))
        passed = score >= quiz.passing_score
        now = utc_now()
        attempt = QuizAttempt(
            learner_id=payload.learner_id,
            quiz_id=quiz_id,
            attempt_number=attempt_number,
            score=score,
            passed=passed,
            answer_payload=json.dumps(payload.answers, sort_keys=True),
            feedback_payload=json.dumps(
                [item.model_dump() for item in feedback], sort_keys=True
            ),
            started_at=now,
            completed_at=now,
        )
        self.session.add(attempt)
        xp_awarded = sum(
            self._award_once(
                payload.learner_id, "quiz", quiz_id, question_id, QUIZ_QUESTION_XP
            )
            for question_id in correct_ids
        )
        if passed:
            xp_awarded += self._award_once(
                payload.learner_id,
                "quiz",
                quiz_id,
                "first_pass",
                QUIZ_FIRST_PASS_XP,
            )
        attempt.xp_awarded = xp_awarded
        best_score = self._update_best_score(payload.learner_id, quiz.lesson_id, score)
        self._record_activity(
            payload.learner_id,
            "quiz_submitted",
            {
                "quiz_id": quiz_id,
                "score": score,
                "passed": passed,
                "xp_awarded": xp_awarded,
            },
        )
        self._apply_xp(payload.learner_id, xp_awarded)
        self._commit()
        return QuizAttemptRead(
            attempt_id=attempt.id,
            quiz_id=quiz_id,
            attempt_number=attempt_number,
            score=score,
            passed=passed,
            feedback=feedback,
            xp_awarded=xp_awarded,
            best_score=best_score,
        )

    def quiz_history(
        self, learner_id: str, quiz_id: str
    ) -> list[QuizAttemptHistoryRead]:
        self._require_learner(learner_id)
        if quiz_id not in self.curriculum.catalog.quizzes:
            raise CurriculumNotFoundError("quiz", quiz_id)
        return [
            self._quiz_history_item(attempt)
            for attempt in self.repository.quiz_attempts(learner_id, quiz_id)
        ]

    def submit_lab(
        self, lab_id: str, payload: LabAttemptCreate, locale: str = "en"
    ) -> LabAttemptRead:
        self._require_learner(payload.learner_id)
        lab = self.curriculum.catalog.labs.get(lab_id)
        if lab is None:
            raise CurriculumNotFoundError("lab", lab_id)
        GamificationService(self.session, self.curriculum).assert_lesson_unlocked(
            payload.learner_id, lab.metadata.lesson_id
        )
        profile = get_validation_profile(lab.metadata.validation_profile)
        checks = localize_lab_checks(profile.validate(payload.submission), locale)
        passed = all(check.passed for check in checks)
        hints_used = self.repository.hint_count(payload.learner_id, lab_id)
        attempt_number = self.repository.lab_attempt_number(payload.learner_id, lab_id)
        xp_awarded = 0
        if passed:
            xp_awarded += self._award_once(
                payload.learner_id, "lab", lab_id, "completion", lab.metadata.xp_reward
            )
            if hints_used == 0:
                xp_awarded += self._award_once(
                    payload.learner_id,
                    "lab",
                    lab_id,
                    "no_hint_bonus",
                    LAB_NO_HINT_BONUS_XP,
                )
        attempt = LabAttempt(
            learner_id=payload.learner_id,
            lab_id=lab_id,
            attempt_number=attempt_number,
            submission_payload=json.dumps(payload.submission, sort_keys=True),
            validation_result=json.dumps(
                [item.model_dump() for item in checks], sort_keys=True
            ),
            hints_used=hints_used,
            passed=passed,
            xp_awarded=xp_awarded,
        )
        self.session.add(attempt)
        self._record_activity(
            payload.learner_id,
            "lab_submitted",
            {"lab_id": lab_id, "passed": passed, "xp_awarded": xp_awarded},
        )
        self._apply_xp(payload.learner_id, xp_awarded)
        self._commit()
        return LabAttemptRead(
            attempt_id=attempt.id,
            lab_id=lab_id,
            attempt_number=attempt_number,
            passed=passed,
            checks=checks,
            hints_used=hints_used,
            xp_awarded=xp_awarded,
        )

    def lab_history(self, learner_id: str, lab_id: str) -> list[LabAttemptHistoryRead]:
        self._require_learner(learner_id)
        if lab_id not in self.curriculum.catalog.labs:
            raise CurriculumNotFoundError("lab", lab_id)
        return [
            self._lab_history_item(attempt)
            for attempt in self.repository.lab_attempts(learner_id, lab_id)
        ]

    def next_hint(
        self, lab_id: str, learner_id: str, locale: str = "en"
    ) -> LabHintRead:
        self._require_learner(learner_id)
        lab = self.curriculum.catalog.labs.get(lab_id)
        if lab is None:
            raise CurriculumNotFoundError("lab", lab_id)
        used = self.repository.hint_count(learner_id, lab_id)
        hint_number = min(used + 1, 4)
        if used < 4:
            self.session.add(
                LabHintUsage(
                    learner_id=learner_id, lab_id=lab_id, hint_number=hint_number
                )
            )
            self._record_activity(
                learner_id, "lab_hint_viewed", {"lab_id": lab_id, "hint": hint_number}
            )
            self._commit()
        stages = (
            "misconception",
            "conceptual_hint",
            "similar_example",
            "full_solution",
        )
        return LabHintRead(
            lab_id=lab_id,
            hint_number=hint_number,
            stage=stages[hint_number - 1],  # type: ignore[arg-type]
            message=localized_lab_hint(
                lab.metadata.validation_profile, hint_number, locale
            ),
            bonus_available=False,
        )

    @staticmethod
    def _question_feedback(
        question: QuizQuestionDefinition,
        answer: str,
        attempt_number: int,
        localized: LocalizedQuizQuestion | None = None,
    ) -> QuizFeedbackRead:
        explanation = localized.explanation if localized else question.explanation
        misconception = (
            localized.feedback.misconception
            if localized
            else question.feedback.misconception
        )
        conceptual_hint = (
            localized.feedback.conceptual_hint
            if localized
            else question.feedback.conceptual_hint
        )
        similar_example = (
            localized.feedback.similar_example
            if localized
            else question.feedback.similar_example
        )
        if answer == question.correct_answer:
            return QuizFeedbackRead(
                question_id=question.id,
                correct=True,
                stage="correct",
                message=explanation,
                correct_answer=question.correct_answer,
            )
        if attempt_number == 1:
            return QuizFeedbackRead(
                question_id=question.id,
                correct=False,
                stage="misconception",
                message=misconception,
            )
        if attempt_number == 2:
            return QuizFeedbackRead(
                question_id=question.id,
                correct=False,
                stage="conceptual_hint",
                message=conceptual_hint,
            )
        if attempt_number == 3:
            return QuizFeedbackRead(
                question_id=question.id,
                correct=False,
                stage="similar_example",
                message=similar_example,
            )
        return QuizFeedbackRead(
            question_id=question.id,
            correct=False,
            stage="full_solution",
            message=explanation,
            correct_answer=question.correct_answer,
        )

    def _award_once(
        self,
        learner_id: str,
        source_type: str,
        source_id: str,
        award_key: str,
        amount: int,
    ) -> int:
        if self.repository.award_exists(learner_id, source_type, source_id, award_key):
            return 0
        self.session.add(
            XpAward(
                learner_id=learner_id,
                source_type=source_type,
                source_id=source_id,
                award_key=award_key,
                amount=amount,
            )
        )
        self.session.flush()
        return amount

    def _apply_xp(self, learner_id: str, amount: int) -> None:
        stats = self.repository.stats(learner_id)
        if stats is None:
            raise AssessmentPersistenceError()
        if amount:
            stats.total_xp += amount
        GamificationService(self.session, self.curriculum).record_meaningful_action(
            learner_id
        )

    def _update_best_score(self, learner_id: str, lesson_id: str, score: int) -> int:
        progress = self.repository.progress(learner_id, lesson_id)
        if progress is None:
            progress = LessonProgress(
                learner_id=learner_id,
                lesson_id=lesson_id,
                status="in_progress",
                percent=0,
                best_score=score,
            )
            self.session.add(progress)
        elif progress.best_score is None or score > progress.best_score:
            progress.best_score = score
        return progress.best_score or 0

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

    def _require_learner(self, learner_id: str) -> None:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise AssessmentPersistenceError() from error
        except Exception:
            self.session.rollback()
            raise

    @staticmethod
    def _quiz_history_item(attempt: QuizAttempt) -> QuizAttemptHistoryRead:
        return QuizAttemptHistoryRead(
            id=attempt.id,
            quiz_id=attempt.quiz_id,
            attempt_number=attempt.attempt_number,
            score=attempt.score,
            passed=attempt.passed,
            answers=json.loads(attempt.answer_payload),
            feedback=[
                QuizFeedbackRead.model_validate(item)
                for item in json.loads(attempt.feedback_payload)
            ],
            xp_awarded=attempt.xp_awarded,
            completed_at=AssessmentService._aware(attempt.completed_at),
        )

    @staticmethod
    def _lab_history_item(attempt: LabAttempt) -> LabAttemptHistoryRead:
        return LabAttemptHistoryRead(
            id=attempt.id,
            lab_id=attempt.lab_id,
            attempt_number=attempt.attempt_number,
            passed=attempt.passed,
            submission=json.loads(attempt.submission_payload),
            checks=[
                LabCheckRead.model_validate(item)
                for item in json.loads(attempt.validation_result)
            ],
            hints_used=attempt.hints_used,
            xp_awarded=attempt.xp_awarded,
            completed_at=AssessmentService._aware(attempt.completed_at),
        )

    @staticmethod
    def _aware(value: datetime) -> datetime:
        return (
            value
            if value.tzinfo is not None
            else value.replace(tzinfo=utc_now().tzinfo)
        )
