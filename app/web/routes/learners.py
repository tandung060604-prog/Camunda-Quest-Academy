"""Learner onboarding and dashboard pages."""

from typing import Annotated, Literal
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.domains.gamification.service import GamificationService
from app.domains.profiles.errors import (
    ProfileNotFoundError,
    ProfilePersistenceError,
    ProfileValidationError,
)
from app.domains.profiles.schemas import LearnerProfileCreate
from app.domains.profiles.service import ALLOWED_AVATARS, ProfileService

router = APIRouter(tags=["learner pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
Locale = Literal["vi", "en"]


def _page_context(settings: Settings) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
    }


@router.get("/onboarding", response_class=HTMLResponse)
def onboarding(request: Request, settings: SettingsDependency) -> HTMLResponse:
    context = _page_context(settings)
    context.update({"avatars": sorted(ALLOWED_AVATARS), "values": {}, "error": None})
    return templates.TemplateResponse(
        request=request,
        name="onboarding.html",
        context=context,
    )


@router.post("/onboarding", response_class=HTMLResponse)
async def submit_onboarding(
    request: Request,
    session: SessionDependency,
    settings: SettingsDependency,
) -> Response:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    values = {key: items[0] for key, items in form.items() if items}
    try:
        profile = ProfileService(session).create(
            LearnerProfileCreate(
                display_name=values.get("display_name", ""),
                email=values.get("email") or None,
                avatar=values.get("avatar", "process-explorer"),
            )
        )
    except ProfileValidationError as error:
        error_message = error.message
    except ValidationError:
        error_message = "Dữ liệu hồ sơ không hợp lệ."
    else:
        return RedirectResponse(
            url=f"/learners/{profile.id}/dashboard",
            status_code=303,
        )

    context = _page_context(settings)
    context.update(
        {
            "avatars": sorted(ALLOWED_AVATARS),
            "values": values,
            "error": error_message,
        }
    )
    return templates.TemplateResponse(
        request=request,
        name="onboarding.html",
        context=context,
        status_code=422,
    )


@router.get("/learners/{learner_id}/dashboard", response_class=HTMLResponse)
def learner_dashboard(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    settings: SettingsDependency,
    curriculum: CurriculumDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    try:
        dashboard = ProfileService(session).dashboard(learner_id)
    except (ProfileNotFoundError, ProfilePersistenceError):
        context = _page_context(settings)
        context["message"] = "Không tìm thấy hồ sơ người học."
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context=context,
            status_code=404,
        )
    context = _page_context(settings)
    context["dashboard"] = dashboard
    gamification = GamificationService(session, curriculum)
    context["gamification"] = gamification.gamification(learner_id, locale)
    context["quests"] = gamification.quests(learner_id)
    context["content_locale"] = locale
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=context,
    )
