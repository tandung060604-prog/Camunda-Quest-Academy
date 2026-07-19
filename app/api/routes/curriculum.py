"""Public curriculum endpoints with private fields projected out."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends

from app.domains.curriculum.schemas import (
    LabRead,
    LessonRead,
    ModuleDetail,
    ModuleSummary,
    QuizRead,
)
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(prefix="/api", tags=["curriculum"])
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
Locale = Literal["vi", "en"]


@router.get("/modules", response_model=list[ModuleSummary])
def list_modules(
    service: CurriculumDependency, locale: Locale = "en"
) -> list[ModuleSummary]:
    return service.list_modules(locale)


@router.get("/modules/{module_slug}", response_model=ModuleDetail)
def read_module(
    module_slug: str, service: CurriculumDependency, locale: Locale = "en"
) -> ModuleDetail:
    return service.module(module_slug, locale)


@router.get("/lessons/{lesson_slug}", response_model=LessonRead)
def read_lesson(
    lesson_slug: str, service: CurriculumDependency, locale: Locale = "en"
) -> LessonRead:
    return service.lesson(lesson_slug, locale)


@router.get("/quizzes/{quiz_id}", response_model=QuizRead)
def read_quiz(
    quiz_id: str, service: CurriculumDependency, locale: Locale = "en"
) -> QuizRead:
    return service.quiz(quiz_id, locale)


@router.get("/labs/{lab_id}", response_model=LabRead)
def read_lab(
    lab_id: str, service: CurriculumDependency, locale: Locale = "en"
) -> LabRead:
    return service.lab(lab_id, locale)
