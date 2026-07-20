"""Learning map and lesson pages."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.curriculum.errors import CurriculumNotFoundError
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.gamification.errors import ContentLockedError
from app.domains.gamification.service import GamificationService
from app.web.auth_context import current_principal

router = APIRouter(tags=["curriculum pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]
SessionDependency = Annotated[Session, Depends(get_session)]
Locale = Literal["vi", "en"]


def _base_context(settings: Settings) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
    }


@router.get("/map", response_class=HTMLResponse)
def learning_map(
    request: Request,
    service: CurriculumDependency,
    settings: SettingsDependency,
    session: SessionDependency,
    learner_id: str | None = None,
    locale: Locale = "vi",
) -> HTMLResponse:
    principal = current_principal(request)
    if learner_id is None and principal is not None:
        learner_id = principal.learner_id
    context = _base_context(settings)
    gamification = GamificationService(session, service) if learner_id else None
    map_overview = (
        gamification.learning_map_overview(learner_id, locale)
        if gamification and learner_id
        else None
    )
    context["modules"] = (
        map_overview.modules if map_overview else service.list_modules(locale)
    )
    context["map_overview"] = map_overview
    context["cultivation"] = (
        gamification.cultivation(learner_id, locale)
        if gamification and learner_id
        else None
    )
    context["learner_id"] = learner_id
    context["content_locale"] = locale
    return templates.TemplateResponse(
        request=request,
        name="map.html",
        context=context,
    )


@router.get("/lessons/{lesson_slug}", response_class=HTMLResponse)
def lesson_page(
    request: Request,
    lesson_slug: str,
    service: CurriculumDependency,
    settings: SettingsDependency,
    session: SessionDependency,
    learner_id: str | None = None,
    locale: Locale = "vi",
) -> HTMLResponse:
    principal = current_principal(request)
    if learner_id is None and principal is not None:
        learner_id = principal.learner_id
    try:
        lesson = service.lesson(lesson_slug, locale)
        if learner_id:
            GamificationService(session, service).assert_lesson_unlocked(
                learner_id, lesson.id
            )
    except (CurriculumNotFoundError, ContentLockedError) as error:
        context = _base_context(settings)
        locked = isinstance(error, ContentLockedError)
        context["message"] = (
            "Hoàn thành module tiên quyết trước khi mở bài học này."
            if locked
            else "Không tìm thấy bài học."
        )
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context=context,
            status_code=409 if locked else 404,
        )
    context = _base_context(settings)
    context["lesson"] = lesson
    context["learner_id"] = learner_id
    context["content_locale"] = locale
    context["region"] = (
        GamificationService(session, service).region_for_lesson(
            learner_id, lesson.id, locale
        )
        if learner_id
        else None
    )
    return templates.TemplateResponse(
        request=request,
        name="lesson.html",
        context=context,
    )
