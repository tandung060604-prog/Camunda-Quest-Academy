"""Server-rendered quiz and lab workflows with progressive enhancement."""

import json
from json import JSONDecodeError
from typing import Annotated, Literal
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.assessments.errors import AssessmentValidationError
from app.domains.assessments.schemas import LabAttemptCreate, QuizAttemptCreate
from app.domains.assessments.service import AssessmentService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.gamification.service import GamificationService

router = APIRouter(tags=["assessment pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]
Locale = Literal["vi", "en"]


def _base_context(
    settings: Settings, learner_id: str, locale: Locale
) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
        "learner_id": learner_id,
        "content_locale": locale,
    }


def _quiz_context(
    settings: Settings,
    learner_id: str,
    quiz_id: str,
    service: AssessmentService,
    locale: Locale,
) -> dict[str, object]:
    quiz = service.curriculum.quiz(quiz_id, locale)
    GamificationService(service.session, service.curriculum).assert_lesson_unlocked(
        learner_id, quiz.lesson_id
    )
    context = _base_context(settings, learner_id, locale)
    context.update(
        {
            "quiz": quiz,
            "history": service.quiz_history(learner_id, quiz_id),
            "region": GamificationService(
                service.session, service.curriculum
            ).region_for_lesson(learner_id, quiz.lesson_id, locale),
            "result": None,
            "error": None,
        }
    )
    return context


def _lab_context(
    settings: Settings,
    learner_id: str,
    lab_id: str,
    service: AssessmentService,
    locale: Locale,
) -> dict[str, object]:
    lab = service.curriculum.lab(lab_id, locale)
    GamificationService(service.session, service.curriculum).assert_lesson_unlocked(
        learner_id, lab.lesson_id
    )
    context = _base_context(settings, learner_id, locale)
    context.update(
        {
            "lab": lab,
            "history": service.lab_history(learner_id, lab_id),
            "region": GamificationService(
                service.session, service.curriculum
            ).region_for_lesson(learner_id, lab.lesson_id, locale),
            "result": None,
            "hint": None,
            "submission_json": "{}",
            "error": None,
        }
    )
    return context


@router.get("/learners/{learner_id}/quizzes/{quiz_id}", response_class=HTMLResponse)
def quiz_page(
    request: Request,
    learner_id: str,
    quiz_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    service = AssessmentService(session, curriculum)
    return templates.TemplateResponse(
        request=request,
        name="quiz.html",
        context=_quiz_context(settings, learner_id, quiz_id, service, locale),
    )


@router.post(
    "/learners/{learner_id}/quizzes/{quiz_id}/submit",
    response_class=HTMLResponse,
)
async def submit_quiz_page(
    request: Request,
    learner_id: str,
    quiz_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    answers = {
        key.removeprefix("answer__"): values[0]
        for key, values in form.items()
        if key.startswith("answer__") and values
    }
    service = AssessmentService(session, curriculum)
    context = _quiz_context(settings, learner_id, quiz_id, service, locale)
    try:
        context["result"] = service.submit_quiz(
            quiz_id,
            QuizAttemptCreate(learner_id=learner_id, answers=answers),
            locale,
        )
        context["history"] = service.quiz_history(learner_id, quiz_id)
        context["region"] = GamificationService(
            session, curriculum
        ).region_for_lesson(
            learner_id,
            curriculum.catalog.quizzes[quiz_id].lesson_id,
            locale,
        )
        status_code = 200
    except AssessmentValidationError as error:
        context["error"] = error.message
        status_code = 422
    return templates.TemplateResponse(
        request=request,
        name="quiz.html",
        context=context,
        status_code=status_code,
    )


@router.get("/learners/{learner_id}/labs/{lab_id}", response_class=HTMLResponse)
def lab_page(
    request: Request,
    learner_id: str,
    lab_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    service = AssessmentService(session, curriculum)
    return templates.TemplateResponse(
        request=request,
        name="lab.html",
        context=_lab_context(settings, learner_id, lab_id, service, locale),
    )


@router.post(
    "/learners/{learner_id}/labs/{lab_id}/submit",
    response_class=HTMLResponse,
)
async def submit_lab_page(
    request: Request,
    learner_id: str,
    lab_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    submission_values = form.get("submission_json", ["{}"])
    submission_json = submission_values[0]
    service = AssessmentService(session, curriculum)
    context = _lab_context(settings, learner_id, lab_id, service, locale)
    context["submission_json"] = submission_json
    try:
        submission = json.loads(submission_json)
        if not isinstance(submission, dict):
            raise ValueError
        context["result"] = service.submit_lab(
            lab_id,
            LabAttemptCreate(learner_id=learner_id, submission=submission),
            locale,
        )
        context["history"] = service.lab_history(learner_id, lab_id)
        context["region"] = GamificationService(
            session, curriculum
        ).region_for_lesson(
            learner_id,
            curriculum.catalog.labs[lab_id].metadata.lesson_id,
            locale,
        )
        status_code = 200
    except (JSONDecodeError, ValueError):
        context["error"] = "Submission must be one valid JSON object."
        status_code = 422
    return templates.TemplateResponse(
        request=request,
        name="lab.html",
        context=context,
        status_code=status_code,
    )


@router.post(
    "/learners/{learner_id}/labs/{lab_id}/hint",
    response_class=HTMLResponse,
)
def lab_hint_page(
    request: Request,
    learner_id: str,
    lab_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    service = AssessmentService(session, curriculum)
    context = _lab_context(settings, learner_id, lab_id, service, locale)
    context["hint"] = service.next_hint(lab_id, learner_id, locale)
    return templates.TemplateResponse(request=request, name="lab.html", context=context)
