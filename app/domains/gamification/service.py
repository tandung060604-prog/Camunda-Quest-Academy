"""Backend-authoritative levels, badges, quests, streaks, and unlocks."""

import json
from datetime import UTC, date, datetime, timedelta

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.curriculum.errors import CurriculumNotFoundError
from app.domains.curriculum.models import ModuleDefinition
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.config import (
    ARTIFACTS,
    CULTIVATION_GATES,
    LEARNING_TIMEZONE,
    LEVELS,
    level_for_xp,
)
from app.domains.gamification.errors import (
    ContentLockedError,
    CultivationGateError,
    GamificationPersistenceError,
)
from app.domains.gamification.repository import GamificationRepository
from app.domains.gamification.schemas import (
    ArtifactRead,
    BadgeRead,
    CultivationRead,
    CultivationRequirementRead,
    GamificationRead,
    LearnerModuleRead,
    LearningMapOverviewRead,
    LearnerProgressRead,
    LessonCompletionRead,
    LessonProgressRead,
    LevelRead,
    QuestRead,
    RegionTaskRead,
)
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import (
    ActivityEvent,
    LearnerBadge,
    LessonProgress,
    utc_now,
)

MEANINGFUL_EVENT_TYPES = frozenset(
    {
        "lesson_completed",
        "quiz_submitted",
        "lab_submitted",
        "practice_day_submitted",
        "practice_day_reviewed",
        "boss_challenge_submitted",
        "capstone_milestone_completed",
    }
)


class GamificationService:
    def __init__(self, session: Session, curriculum: CurriculumService) -> None:
        self.session = session
        self.curriculum = curriculum
        self.repository = GamificationRepository(session)

    def gamification(self, learner_id: str, locale: str = "en") -> GamificationRead:
        stats = self._require_stats(learner_id)
        earned = {
            item.badge_id: item for item in self.repository.learner_badges(learner_id)
        }
        badges = [
            BadgeRead(
                slug=badge.slug,
                title=badge.title,
                description=badge.description,
                icon=badge.icon,
                unlocked=badge.id in earned,
                unlocked_at=(
                    earned[badge.id].unlocked_at if badge.id in earned else None
                ),
            )
            for badge in self.repository.badges()
        ]
        unlocked_badge_slugs = {badge.slug for badge in badges if badge.unlocked}
        return GamificationRead(
            learner_id=learner_id,
            total_xp=stats.total_xp,
            level=self._level_read(stats.total_xp),
            cultivation=self.cultivation(learner_id, locale),
            streak_count=stats.streak_count,
            last_meaningful_activity_date=stats.last_meaningful_activity_date,
            badges=badges,
            artifacts=[
                ArtifactRead(
                    slug=artifact.slug,
                    source_badge_slug=artifact.source_badge_slug,
                    name_vi=artifact.name_vi,
                    name_en=artifact.name_en,
                    description_vi=artifact.description_vi,
                    description_en=artifact.description_en,
                    symbol=artifact.symbol,
                    unlocked=artifact.source_badge_slug in unlocked_badge_slugs,
                )
                for artifact in ARTIFACTS
            ],
        )

    def cultivation(self, learner_id: str, locale: str = "en") -> CultivationRead:
        stats = self._require_stats(learner_id)
        realm_number = self._cultivation_realm_number(learner_id)
        current_level = LEVELS[realm_number - 1]
        if realm_number == len(LEVELS):
            return CultivationRead(
                realm_number=realm_number,
                realm_vi=current_level.realm_vi,
                realm_en=current_level.realm_en,
                title_vi=current_level.cultivation_title_vi,
                next_realm_vi=None,
                next_realm_en=None,
                progress_percent=100,
                xp_ready=True,
                competency_ready=True,
                ready_for_breakthrough=False,
                requirements=[],
                recommended_action=(
                    "Bạn đã lĩnh hội toàn bộ hành trình Camunda 7."
                    if locale == "vi"
                    else "You have mastered the complete Camunda 7 journey."
                ),
                recommended_url=f"/learners/{learner_id}/assessment",
            )

        next_level = LEVELS[realm_number]
        gate = CULTIVATION_GATES[realm_number]
        xp_ready = stats.total_xp >= next_level.minimum_xp
        requirements = [
            CultivationRequirementRead(
                id=f"xp-{next_level.number}",
                kind="xp",
                label=(
                    f"Tích lũy {next_level.minimum_xp} XP"
                    if locale == "vi"
                    else f"Accumulate {next_level.minimum_xp} XP"
                ),
                current=min(stats.total_xp, next_level.minimum_xp),
                target=next_level.minimum_xp,
                completed=xp_ready,
            )
        ]
        missing_modules: list[tuple[ModuleDefinition, str]] = []
        for module_id in gate.required_module_ids:
            module = self.curriculum.catalog.modules[module_id]
            completed = self.module_completed(learner_id, module_id)
            title, _description = self.curriculum.localized_module(module, locale)
            first_lesson_slug = self._first_lesson_slug(module_id)
            action_url = (
                f"/lessons/{first_lesson_slug}?learner_id={learner_id}&locale={locale}"
                if first_lesson_slug
                else f"/map?learner_id={learner_id}&locale={locale}"
            )
            requirements.append(
                CultivationRequirementRead(
                    id=module_id,
                    kind="module_mastery",
                    label=(
                        f"Tinh thông học vực {title}"
                        if locale == "vi"
                        else f"Master the {title} region"
                    ),
                    current=int(completed),
                    target=1,
                    completed=completed,
                    action_url=action_url,
                )
            )
            if not completed:
                missing_modules.append((module, action_url))

        competency_ready = not missing_modules
        ready = xp_ready and competency_ready
        if missing_modules:
            module, recommended_url = missing_modules[0]
            title, _description = self.curriculum.localized_module(module, locale)
            recommended_action = (
                f"Tiếp tục học vực {title} để củng cố năng lực."
                if locale == "vi"
                else f"Continue the {title} region to strengthen competency."
            )
        elif not xp_ready:
            recommended_url = f"/map?learner_id={learner_id}&locale={locale}"
            recommended_action = (
                f"Tiếp tục công khóa để tích lũy thêm {next_level.minimum_xp - stats.total_xp} XP."
                if locale == "vi"
                else f"Continue your studies to earn {next_level.minimum_xp - stats.total_xp} more XP."
            )
        else:
            recommended_url = (
                f"/map?learner_id={learner_id}&locale={locale}#breakthrough"
            )
            recommended_action = (
                f"Đã đủ điều kiện tấn thăng {next_level.realm_vi}."
                if locale == "vi"
                else f"You are ready to break through to {next_level.realm_en}."
            )

        module_requirements = requirements[1:]
        mastery_percent = (
            round(
                sum(item.completed for item in module_requirements)
                * 100
                / len(module_requirements)
            )
            if module_requirements
            else 100
        )
        xp_percent = min(round(stats.total_xp * 100 / next_level.minimum_xp), 100)
        return CultivationRead(
            realm_number=realm_number,
            realm_vi=current_level.realm_vi,
            realm_en=current_level.realm_en,
            title_vi=current_level.cultivation_title_vi,
            next_realm_vi=next_level.realm_vi,
            next_realm_en=next_level.realm_en,
            progress_percent=min(xp_percent, mastery_percent),
            xp_ready=xp_ready,
            competency_ready=competency_ready,
            ready_for_breakthrough=ready,
            requirements=requirements,
            recommended_action=recommended_action,
            recommended_url=recommended_url,
        )

    def break_through(self, learner_id: str, locale: str = "en") -> CultivationRead:
        state = self.cultivation(learner_id, locale)
        if state.next_realm_vi is None:
            return state
        if not state.ready_for_breakthrough:
            raise CultivationGateError(state.realm_number)
        next_realm = state.realm_number + 1
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type="cultivation_breakthrough",
                payload_json=json.dumps({"realm_number": next_realm}, sort_keys=True),
            )
        )
        self._commit()
        return self.cultivation(learner_id, locale)

    def badges(self) -> list[BadgeRead]:
        return [
            BadgeRead(
                slug=badge.slug,
                title=badge.title,
                description=badge.description,
                icon=badge.icon,
            )
            for badge in self.repository.badges()
        ]

    def quests(
        self, learner_id: str, learning_date: date | None = None
    ) -> list[QuestRead]:
        self._require_learner(learner_id)
        target_date = learning_date or datetime.now(LEARNING_TIMEZONE).date()
        activities = [
            event
            for event in self.repository.activities(learner_id)
            if self._learning_date(event.created_at) == target_date
        ]
        quiz_attempts = [
            attempt
            for attempt in self.repository.quiz_attempts(learner_id)
            if self._learning_date(attempt.completed_at) == target_date
        ]
        awards = [
            award
            for award in self.repository.xp_awards(learner_id)
            if self._learning_date(award.created_at) == target_date
        ]
        correct_answers = sum(
            sum(
                bool(item.get("correct"))
                for item in json.loads(attempt.feedback_payload)
            )
            for attempt in quiz_attempts
        )
        practice_actions = sum(
            event.event_type in {"practice_day_submitted", "practice_day_reviewed"}
            for event in activities
        )
        meaningful = sum(
            event.event_type in MEANINGFUL_EVENT_TYPES for event in activities
        )
        values = (
            (
                "quiz-step",
                "Quiz Step",
                "Submit one quiz attempt.",
                len(quiz_attempts),
                1,
            ),
            (
                "three-correct",
                "Three Correct",
                "Answer three quiz questions correctly.",
                correct_answers,
                3,
            ),
            (
                "practice-step",
                "Practice Step",
                "Submit or advance one reviewed practice day.",
                practice_actions,
                1,
            ),
            (
                "xp-sprint",
                "XP Sprint",
                "Earn 50 XP from learning achievements.",
                sum(item.amount for item in awards),
                50,
            ),
            (
                "two-actions",
                "Two Meaningful Actions",
                "Complete two meaningful learning actions.",
                meaningful,
                2,
            ),
        )
        return [
            QuestRead(
                id=identifier,
                title=title,
                description=description,
                current=min(current, target),
                target=target,
                completed=current >= target,
            )
            for identifier, title, description, current, target in values
        ]

    def learning_map(
        self, learner_id: str, locale: str = "en"
    ) -> list[LearnerModuleRead]:
        self._require_learner(learner_id)
        modules = [
            self._module_read(learner_id, module, locale)
            for module in sorted(
                self.curriculum.catalog.modules.values(), key=lambda item: item.order
            )
        ]
        for index, module in enumerate(modules):
            if not module.completed:
                continue
            next_region = next(
                (
                    candidate
                    for candidate in modules[index + 1 :]
                    if not candidate.locked and not candidate.completed
                ),
                None,
            )
            if next_region is not None:
                module.next_action_url = next_region.next_action_url
                module.next_action_label = (
                    f"Mở ải tiếp theo: {next_region.title}"
                    if locale == "vi"
                    else f"Open the next region: {next_region.title}"
                )
            elif index == len(modules) - 1:
                module.next_action_url = f"/learners/{learner_id}/capstone"
                module.next_action_label = (
                    "Bắt đầu capstone Smart Lab"
                    if locale == "vi"
                    else "Begin the Smart Lab capstone"
                )
        return modules

    def region_for_lesson(
        self,
        learner_id: str,
        lesson_id: str,
        locale: str = "en",
    ) -> LearnerModuleRead:
        lesson = self.curriculum.catalog.lessons.get(lesson_id)
        if lesson is None:
            raise CurriculumNotFoundError("lesson", lesson_id)
        return next(
            module
            for module in self.learning_map(learner_id, locale)
            if module.id == lesson.metadata.module_id
        )

    def learning_map_overview(
        self, learner_id: str, locale: str = "en"
    ) -> LearningMapOverviewRead:
        modules = self.learning_map(learner_id, locale)
        completed_regions = sum(module.completed for module in modules)
        current_region = next(
            (
                module
                for module in modules
                if not module.locked and not module.completed
            ),
            modules[-1] if modules else None,
        )
        journey_percent = (
            int(round(sum(module.progress_percent for module in modules) / len(modules)))
            if modules
            else 0
        )
        return LearningMapOverviewRead(
            learner_id=learner_id,
            modules=modules,
            completed_regions=completed_regions,
            total_regions=len(modules),
            journey_percent=journey_percent,
            current_region=current_region,
        )

    def progress(self, learner_id: str) -> LearnerProgressRead:
        self._require_learner(learner_id)
        existing = {
            item.lesson_id: item
            for item in self.repository.all_lesson_progress(learner_id)
        }
        lessons = []
        for definition in sorted(
            self.curriculum.catalog.lessons.values(),
            key=lambda item: (
                self.curriculum.catalog.modules[item.metadata.module_id].order,
                item.metadata.order,
            ),
        ):
            progress = existing.get(definition.metadata.id)
            lessons.append(
                LessonProgressRead(
                    lesson_id=definition.metadata.id,
                    status=progress.status if progress else "not_started",
                    percent=progress.percent if progress else 0,
                    best_score=progress.best_score if progress else None,
                    completed_at=progress.completed_at if progress else None,
                )
            )
        return LearnerProgressRead(
            learner_id=learner_id,
            modules=self.learning_map(learner_id),
            lessons=lessons,
        )

    def complete_lesson(self, learner_id: str, lesson_id: str) -> LessonCompletionRead:
        stats = self._require_stats(learner_id)
        lesson = self.curriculum.catalog.lessons.get(lesson_id)
        if lesson is None:
            raise CurriculumNotFoundError("lesson", lesson_id)
        self.assert_lesson_unlocked(learner_id, lesson_id)
        progress = self.repository.lesson_progress(learner_id, lesson_id)
        if progress is not None and progress.status == "completed":
            return LessonCompletionRead(
                lesson=self._lesson_progress_read(progress),
                xp_awarded=0,
                total_xp=stats.total_xp,
                level=self._level_read(stats.total_xp),
                newly_unlocked_badges=[],
            )
        if progress is None:
            progress = LessonProgress(learner_id=learner_id, lesson_id=lesson_id)
            self.session.add(progress)
        progress.status = "completed"
        progress.percent = 100
        progress.completed_at = utc_now()
        xp_awarded = self._award_once(
            learner_id,
            "lesson",
            lesson_id,
            "completion",
            lesson.metadata.xp_reward,
        )
        stats.total_xp += xp_awarded
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type="lesson_completed",
                payload_json=json.dumps(
                    {"lesson_id": lesson_id, "xp_awarded": xp_awarded}, sort_keys=True
                ),
            )
        )
        new_badges = self.record_meaningful_action(learner_id)
        self._commit()
        return LessonCompletionRead(
            lesson=self._lesson_progress_read(progress),
            xp_awarded=xp_awarded,
            total_xp=stats.total_xp,
            level=self._level_read(stats.total_xp),
            newly_unlocked_badges=new_badges,
        )

    def record_meaningful_action(
        self, learner_id: str, learning_date: date | None = None
    ) -> list[BadgeRead]:
        stats = self._require_stats(learner_id)
        today = learning_date or datetime.now(LEARNING_TIMEZONE).date()
        previous = stats.last_meaningful_activity_date
        if previous != today:
            stats.streak_count = (
                stats.streak_count + 1 if previous == today - timedelta(days=1) else 1
            )
            stats.last_meaningful_activity_date = today
        stats.current_level = level_for_xp(stats.total_xp).number
        return self._unlock_eligible_badges(learner_id)

    def refresh_achievements(self, learner_id: str) -> list[BadgeRead]:
        """Refresh level and badges without counting a learning-day action."""
        stats = self._require_stats(learner_id)
        stats.current_level = level_for_xp(stats.total_xp).number
        return self._unlock_eligible_badges(learner_id)

    def assert_lesson_unlocked(self, learner_id: str, lesson_id: str) -> None:
        lesson = self.curriculum.catalog.lessons.get(lesson_id)
        if lesson is None:
            raise CurriculumNotFoundError("lesson", lesson_id)
        if self.repository.is_admin_learner(learner_id):
            return
        module = self.curriculum.catalog.modules[lesson.metadata.module_id]
        if module.unlock.type == "module_completed" and module.unlock.module_id:
            if not self.module_completed(learner_id, module.unlock.module_id):
                raise ContentLockedError(lesson_id, module.unlock.module_id)

    def module_completed(self, learner_id: str, module_id: str) -> bool:
        module = self.curriculum.catalog.modules.get(module_id)
        if module is None:
            return False
        lesson_ids, quiz_ids, lab_ids = self._module_assessments(module_id)
        return (
            all(
                (progress := self.repository.lesson_progress(learner_id, lesson_id))
                is not None
                and progress.status == "completed"
                for lesson_id in lesson_ids
            )
            and all(
                self.repository.has_passed_quiz(learner_id, quiz_id)
                for quiz_id in quiz_ids
            )
            and all(
                self.repository.has_passed_lab(learner_id, lab_id) for lab_id in lab_ids
            )
        )

    def _module_read(
        self, learner_id: str, module: ModuleDefinition, locale: str = "en"
    ) -> LearnerModuleRead:
        lesson_ids, quiz_ids, lab_ids = self._module_assessments(module.id)
        tasks: list[RegionTaskRead] = []
        required_lessons = sorted(
            (
                lesson
                for lesson in self.curriculum.catalog.lessons.values()
                if lesson.metadata.id in lesson_ids
            ),
            key=lambda item: item.metadata.order,
        )
        for lesson in required_lessons:
            progress = self.repository.lesson_progress(
                learner_id, lesson.metadata.id
            )
            tasks.append(
                RegionTaskRead(
                    id=lesson.metadata.id,
                    kind="lesson",
                    title=self.curriculum.lesson(lesson.metadata.slug, locale).title,
                    completed=progress is not None and progress.status == "completed",
                    action_url=(
                        f"/lessons/{lesson.metadata.slug}?learner_id={learner_id}"
                        f"&locale={locale}"
                    ),
                )
            )
            for quiz in self.curriculum.catalog.quizzes.values():
                if quiz.id not in quiz_ids or quiz.lesson_id != lesson.metadata.id:
                    continue
                tasks.append(
                    RegionTaskRead(
                        id=quiz.id,
                        kind="quiz",
                        title=self.curriculum.quiz(quiz.id, locale).title,
                        completed=self.repository.has_passed_quiz(
                            learner_id, quiz.id
                        ),
                        action_url=(
                            f"/learners/{learner_id}/quizzes/{quiz.id}"
                            f"?locale={locale}"
                        ),
                    )
                )
            for lab in self.curriculum.catalog.labs.values():
                if (
                    lab.metadata.id not in lab_ids
                    or lab.metadata.lesson_id != lesson.metadata.id
                ):
                    continue
                tasks.append(
                    RegionTaskRead(
                        id=lab.metadata.id,
                        kind="lab",
                        title=self.curriculum.lab(lab.metadata.id, locale).title,
                        completed=self.repository.has_passed_lab(
                            learner_id, lab.metadata.id
                        ),
                        action_url=(
                            f"/learners/{learner_id}/labs/{lab.metadata.id}"
                            f"?locale={locale}"
                        ),
                    )
                )
        completed_parts = sum(task.completed for task in tasks)
        total_parts = len(tasks)
        completed = total_parts > 0 and completed_parts == total_parts
        locked = (
            not self.repository.is_admin_learner(learner_id)
            and module.unlock.type == "module_completed"
            and module.unlock.module_id is not None
            and not self.module_completed(learner_id, module.unlock.module_id)
        )
        lesson_definitions = [
            lesson
            for lesson in self.curriculum.catalog.lessons.values()
            if lesson.metadata.module_id == module.id
        ]
        first_lesson = min(
            lesson_definitions, key=lambda item: item.metadata.order, default=None
        )
        title, description = self.curriculum.localized_module(module, locale)
        return LearnerModuleRead(
            id=module.id,
            slug=module.slug,
            title=title,
            order=module.order,
            description=description,
            total_xp=module.total_xp,
            locked=locked,
            lock_reason=(
                (
                    f"Hoàn thành {module.unlock.module_id} trước"
                    if locale == "vi"
                    else f"Complete {module.unlock.module_id} first"
                )
                if locked
                else None
            ),
            lesson_count=len(lesson_ids),
            quiz_count=len(quiz_ids),
            lab_count=len(lab_ids),
            first_lesson_slug=first_lesson.metadata.slug if first_lesson else None,
            completed_parts=completed_parts,
            total_parts=total_parts,
            progress_percent=round(completed_parts * 100 / total_parts)
            if total_parts
            else 0,
            completed=completed,
            tasks=tasks,
            next_action_url=(
                next((task.action_url for task in tasks if not task.completed), None)
                if not locked
                else None
            ),
            next_action_label=(
                next(
                    (
                        (
                            f"Tiếp theo: {task.title}"
                            if locale == "vi"
                            else f"Next: {task.title}"
                        )
                        for task in tasks
                        if not task.completed
                    ),
                    None,
                )
                if not locked
                else None
            ),
        )

    def _unlock_eligible_badges(self, learner_id: str) -> list[BadgeRead]:
        earned_ids = {
            item.badge_id for item in self.repository.learner_badges(learner_id)
        }
        completed_lessons = sum(
            item.status == "completed"
            for item in self.repository.all_lesson_progress(learner_id)
        )
        quiz_ids = set(self.curriculum.catalog.quizzes)
        all_quizzes_passed = bool(quiz_ids) and all(
            self.repository.has_passed_quiz(learner_id, quiz_id) for quiz_id in quiz_ids
        )
        activity_types = {
            item.event_type for item in self.repository.activities(learner_id)
        }
        unlocked: list[BadgeRead] = []
        for badge in self.repository.badges():
            rule = json.loads(badge.unlock_rule)
            eligible = False
            if rule["type"] == "lessons_completed":
                eligible = completed_lessons >= int(rule["value"])
            elif rule["type"] == "module_completed":
                eligible = self.module_completed(learner_id, str(rule["value"]))
            elif rule["type"] == "all_quizzes_passed":
                eligible = all_quizzes_passed
            elif rule["type"] == "capstone_completed":
                eligible = "capstone_completed" in activity_types
            elif rule["type"] == "certificate_issued":
                eligible = "certificate_issued" in activity_types
            if not eligible or badge.id in earned_ids:
                continue
            learner_badge = LearnerBadge(learner_id=learner_id, badge_id=badge.id)
            self.session.add(learner_badge)
            self.session.flush()
            self.session.add(
                ActivityEvent(
                    learner_id=learner_id,
                    event_type="badge_unlocked",
                    payload_json=json.dumps({"badge": badge.slug}),
                )
            )
            unlocked.append(
                BadgeRead(
                    slug=badge.slug,
                    title=badge.title,
                    description=badge.description,
                    icon=badge.icon,
                    unlocked=True,
                    unlocked_at=learner_badge.unlocked_at,
                )
            )
        return unlocked

    def _module_assessments(
        self, module_id: str
    ) -> tuple[list[str], list[str], list[str]]:
        lesson_ids = [
            lesson.metadata.id
            for lesson in self.curriculum.catalog.lessons.values()
            if lesson.metadata.module_id == module_id and lesson.metadata.required
        ]
        lesson_id_set = set(lesson_ids)
        quiz_ids = [
            quiz.id
            for quiz in self.curriculum.catalog.quizzes.values()
            if quiz.lesson_id in lesson_id_set
        ]
        lab_ids = [
            lab.metadata.id
            for lab in self.curriculum.catalog.labs.values()
            if lab.metadata.lesson_id in lesson_id_set and lab.metadata.required
        ]
        return lesson_ids, quiz_ids, lab_ids

    def _first_lesson_slug(self, module_id: str) -> str | None:
        lessons = [
            lesson
            for lesson in self.curriculum.catalog.lessons.values()
            if lesson.metadata.module_id == module_id
        ]
        first_lesson = min(
            lessons,
            key=lambda item: item.metadata.order,
            default=None,
        )
        return first_lesson.metadata.slug if first_lesson else None

    def _cultivation_realm_number(self, learner_id: str) -> int:
        realm_number = 1
        for event in self.repository.activities(learner_id):
            if event.event_type != "cultivation_breakthrough":
                continue
            try:
                candidate = int(json.loads(event.payload_json)["realm_number"])
            except (KeyError, TypeError, ValueError, json.JSONDecodeError):
                continue
            if 1 <= candidate <= len(LEVELS):
                realm_number = max(realm_number, candidate)
        return realm_number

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

    def _require_learner(self, learner_id: str) -> None:
        if self.repository.learner(learner_id) is None:
            raise ProfileNotFoundError(learner_id)

    def _require_stats(self, learner_id: str):  # type: ignore[no-untyped-def]
        self._require_learner(learner_id)
        stats = self.repository.stats(learner_id)
        if stats is None:
            raise GamificationPersistenceError()
        return stats

    def _commit(self) -> None:
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            raise GamificationPersistenceError() from error
        except Exception:
            self.session.rollback()
            raise

    @staticmethod
    def _level_read(total_xp: int) -> LevelRead:
        current = level_for_xp(total_xp)
        next_level = next(
            (level for level in LEVELS if level.number == current.number + 1), None
        )
        return LevelRead(
            number=current.number,
            name=current.name,
            minimum_xp=current.minimum_xp,
            next_level_xp=next_level.minimum_xp if next_level else None,
            xp_to_next_level=max(next_level.minimum_xp - total_xp, 0)
            if next_level
            else None,
            realm_vi=current.realm_vi,
            realm_en=current.realm_en,
            cultivation_title_vi=current.cultivation_title_vi,
            progress_percent=(
                min(
                    round(
                        (total_xp - current.minimum_xp)
                        * 100
                        / (next_level.minimum_xp - current.minimum_xp)
                    ),
                    100,
                )
                if next_level
                else 100
            ),
        )

    @staticmethod
    def _lesson_progress_read(progress: LessonProgress) -> LessonProgressRead:
        return LessonProgressRead(
            lesson_id=progress.lesson_id,
            status=progress.status,
            percent=progress.percent,
            best_score=progress.best_score,
            completed_at=progress.completed_at,
        )

    @staticmethod
    def _learning_date(value: datetime) -> date:
        aware = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
        return aware.astimezone(LEARNING_TIMEZONE).date()
