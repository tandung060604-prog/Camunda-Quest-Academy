"""Server-rendered lesson completion and achievement feedback."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.gamification.service import GamificationService

router = APIRouter(tags=["gamification pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]
Locale = Literal["vi", "en"]


@router.post(
    "/learners/{learner_id}/lessons/{lesson_id}/complete",
    response_class=HTMLResponse,
)
def complete_lesson_page(
    request: Request,
    learner_id: str,
    lesson_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    result = GamificationService(session, curriculum).complete_lesson(
        learner_id, lesson_id
    )
    region = GamificationService(session, curriculum).region_for_lesson(
        learner_id, lesson_id, locale
    )
    return templates.TemplateResponse(
        request=request,
        name="achievement.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
            "learner_id": learner_id,
            "result": result,
            "region": region,
            "content_locale": locale,
        },
    )


@router.post(
    "/learners/{learner_id}/cultivation/breakthrough",
    response_class=HTMLResponse,
)
def cultivation_breakthrough_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    cultivation = GamificationService(session, curriculum).break_through(
        learner_id, locale
    )
    return templates.TemplateResponse(
        request=request,
        name="breakthrough.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
            "learner_id": learner_id,
            "cultivation": cultivation,
            "content_locale": locale,
        },
    )
