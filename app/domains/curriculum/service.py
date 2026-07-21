"""Curriculum queries and safe public projections."""

from functools import lru_cache
from pathlib import Path

from app.core.config import PROJECT_ROOT
from app.domains.curriculum.errors import CurriculumNotFoundError
from app.domains.curriculum.loader import load_catalog
from app.domains.curriculum.models import (
    CurriculumLocale,
    LessonDefinition,
    LocalizedQuizQuestion,
    ModuleDefinition,
)
from app.domains.curriculum.schemas import (
    LabRead,
    LessonRead,
    LessonSummary,
    ModuleDetail,
    ModuleSummary,
    QuizOptionRead,
    QuizQuestionRead,
    QuizRead,
)


class CurriculumService:
    def __init__(self, content_root: Path) -> None:
        self.catalog = load_catalog(content_root)

    def list_modules(self, locale: str = "en") -> list[ModuleSummary]:
        return [
            self._module_summary(module_id, locale)
            for module_id in sorted(
                self.catalog.modules,
                key=lambda item: self.catalog.modules[item].order,
            )
        ]

    def module(self, slug: str, locale: str = "en") -> ModuleDetail:
        module = self.catalog.modules_by_slug.get(slug)
        if module is None:
            raise CurriculumNotFoundError("module", slug)
        summary = self._module_summary(module.id, locale)
        lessons = sorted(
            (
                lesson
                for lesson in self.catalog.lessons.values()
                if lesson.metadata.module_id == module.id
            ),
            key=lambda item: item.metadata.order,
        )
        return ModuleDetail(
            **summary.model_dump(),
            lessons=[self._lesson_summary(lesson, locale) for lesson in lessons],
        )

    def lesson(self, slug: str, locale: str = "en") -> LessonRead:
        lesson = self.catalog.lessons_by_slug.get(slug)
        if lesson is None:
            raise CurriculumNotFoundError("lesson", slug)
        quiz_id = next(
            (
                quiz.id
                for quiz in self.catalog.quizzes.values()
                if quiz.lesson_id == lesson.metadata.id
            ),
            None,
        )
        lab_id = next(
            (
                lab.metadata.id
                for lab in self.catalog.labs.values()
                if lab.metadata.lesson_id == lesson.metadata.id
            ),
            None,
        )
        localized = self._locale(locale)
        localized_lesson = localized.lessons.get(lesson.metadata.id) if localized else None
        payload = lesson.metadata.model_dump()
        if localized_lesson:
            payload["title"] = localized_lesson.title
            payload["objectives"] = list(localized_lesson.objectives)
        return LessonRead(
            **payload,
            content_html=(
                localized_lesson.content_html
                if localized_lesson
                else lesson.content_html
            ),
            quiz_id=quiz_id,
            lab_id=lab_id,
        )

    def quiz(self, quiz_id: str, locale: str = "en") -> QuizRead:
        quiz = self.catalog.quizzes.get(quiz_id)
        if quiz is None:
            raise CurriculumNotFoundError("quiz", quiz_id)
        localized = self._locale(locale)
        localized_quiz = localized.quizzes.get(quiz_id) if localized else None
        return QuizRead(
            id=quiz.id,
            lesson_id=quiz.lesson_id,
            title=localized_quiz.title if localized_quiz else quiz.title,
            passing_score=quiz.passing_score,
            questions=[
                QuizQuestionRead(
                    id=question.id,
                    type=question.type,
                    category=question.category,
                    prompt=(
                        localized_question.prompt
                        if localized_question
                        else question.prompt
                    ),
                    difficulty=question.difficulty,
                    options=[
                        QuizOptionRead(
                            id=option.id,
                            text=(
                                localized_question.options[option.id]
                                if localized_question
                                else option.text
                            ),
                        )
                        for option in question.options
                    ],
                )
                for question in quiz.questions
                for localized_question in [
                    localized_quiz.questions.get(question.id)
                    if localized_quiz
                    else None
                ]
            ],
        )

    def lab(self, lab_id: str, locale: str = "en") -> LabRead:
        lab = self.catalog.labs.get(lab_id)
        if lab is None:
            raise CurriculumNotFoundError("lab", lab_id)
        localized = self._locale(locale)
        localized_lab = localized.labs.get(lab_id) if localized else None
        payload = lab.metadata.model_dump(exclude={"validation_profile"})
        if localized_lab:
            payload["title"] = localized_lab.title
        return LabRead(
            **payload,
            content_html=localized_lab.content_html if localized_lab else lab.content_html,
        )

    def localized_quiz_question(
        self,
        quiz_id: str,
        question_id: str,
        locale: str,
    ) -> LocalizedQuizQuestion | None:
        localized = self._locale(locale)
        if localized is None:
            return None
        quiz = localized.quizzes.get(quiz_id)
        return quiz.questions.get(question_id) if quiz else None

    def localized_module(
        self, module: ModuleDefinition, locale: str
    ) -> tuple[str, str]:
        localized = self._locale(locale)
        module_copy = localized.modules.get(module.id) if localized else None
        return (
            module_copy.title if module_copy else module.title,
            module_copy.description if module_copy else module.description,
        )

    def translation_coverage(self, locale: str) -> dict[str, tuple[int, int]]:
        localized = self._locale(locale)
        if localized is None:
            return {}
        translated_questions = sum(
            len(quiz.questions) for quiz in localized.quizzes.values()
        )
        canonical_questions = sum(
            len(quiz.questions) for quiz in self.catalog.quizzes.values()
        )
        return {
            "modules": (len(localized.modules), len(self.catalog.modules)),
            "lessons": (len(localized.lessons), len(self.catalog.lessons)),
            "quizzes": (len(localized.quizzes), len(self.catalog.quizzes)),
            "quiz_questions": (translated_questions, canonical_questions),
            "labs": (len(localized.labs), len(self.catalog.labs)),
            "glossary": (len(localized.glossary), len(self.catalog.glossary)),
        }

    def _locale(self, locale: str) -> CurriculumLocale | None:
        return self.catalog.locales.get(locale) if locale != "en" else None

    def _module_summary(self, module_id: str, locale: str = "en") -> ModuleSummary:
        module = self.catalog.modules[module_id]
        title, description = self.localized_module(module, locale)
        locked = module.unlock.type != "always"
        lesson_count = sum(
            lesson.metadata.module_id == module.id
            for lesson in self.catalog.lessons.values()
        )
        first_lesson = min(
            (
                lesson
                for lesson in self.catalog.lessons.values()
                if lesson.metadata.module_id == module.id
            ),
            key=lambda item: item.metadata.order,
            default=None,
        )
        return ModuleSummary(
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
            lesson_count=lesson_count,
            first_lesson_slug=(first_lesson.metadata.slug if first_lesson else None),
        )

    def _lesson_summary(
        self, lesson: LessonDefinition, locale: str = "en"
    ) -> LessonSummary:
        metadata = lesson.metadata
        localized = self._locale(locale)
        localized_lesson = localized.lessons.get(metadata.id) if localized else None
        return LessonSummary(
            id=metadata.id,
            slug=metadata.slug,
            title=localized_lesson.title if localized_lesson else metadata.title,
            order=metadata.order,
            estimated_minutes=metadata.estimated_minutes,
            xp_reward=metadata.xp_reward,
            required=metadata.required,
        )


@lru_cache
def get_curriculum_service() -> CurriculumService:
    return CurriculumService(PROJECT_ROOT / "content")
