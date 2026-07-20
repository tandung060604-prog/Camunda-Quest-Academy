"""Login, logout, and signed-in profile management pages."""

from typing import Annotated
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.auth.errors import InvalidCredentialsError
from app.domains.auth.schemas import LoginCredentials
from app.domains.auth.service import AuthService
from app.domains.profiles.errors import ProfileValidationError
from app.domains.profiles.schemas import LearnerProfileUpdate
from app.domains.profiles.service import ALLOWED_AVATARS, ProfileService
from app.web.auth_context import (
    clear_session_cookie,
    current_principal,
    set_session_cookie,
)

router = APIRouter(tags=["authentication pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]


def _safe_next(value: str | None) -> str | None:
    if (
        not value
        or len(value) > 500
        or not value.startswith("/")
        or value.startswith("//")
    ):
        return None
    return value


def _base_context(settings: Settings) -> dict[str, object]:
    return {"app_name": settings.app_name, "operating_mode": settings.operating_mode}


@router.get("/login", response_class=HTMLResponse)
def login_page(
    request: Request,
    settings: SettingsDependency,
    next: str | None = None,
) -> Response:
    principal = current_principal(request)
    if principal:
        destination = (
            "/admin"
            if principal.is_admin
            else f"/learners/{principal.learner_id}/dashboard"
        )
        return RedirectResponse(destination, status_code=303)
    context = _base_context(settings)
    context.update({"error": None, "username": "", "next": _safe_next(next) or ""})
    return templates.TemplateResponse(request=request, name="login.html", context=context)


@router.post("/login", response_class=HTMLResponse)
async def submit_login(
    request: Request,
    session: SessionDependency,
    settings: SettingsDependency,
) -> Response:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    username = form.get("username", [""])[0]
    next_url = _safe_next(form.get("next", [""])[0])
    try:
        account, token = AuthService(session, settings).authenticate(
            LoginCredentials(
                username=username,
                password=form.get("password", [""])[0],
            )
        )
    except (InvalidCredentialsError, ValidationError):
        context = _base_context(settings)
        context.update(
            {
                "error": "Tên đăng nhập hoặc mật khẩu không đúng.",
                "username": username,
                "next": next_url or "",
            }
        )
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context=context,
            status_code=401,
        )
    destination = next_url or (
        "/admin"
        if account.role == "admin"
        else f"/learners/{account.learner_id}/dashboard"
    )
    response = RedirectResponse(destination, status_code=303)
    set_session_cookie(response, token, settings)
    return response


@router.post("/logout")
def logout() -> Response:
    response = RedirectResponse("/login", status_code=303)
    clear_session_cookie(response)
    return response


@router.get("/account/profile", response_class=HTMLResponse)
def edit_profile_page(
    request: Request,
    session: SessionDependency,
    settings: SettingsDependency,
) -> Response:
    principal = current_principal(request)
    if principal is None:
        return RedirectResponse("/login?next=/account/profile", status_code=303)
    profile = ProfileService(session).get(principal.learner_id)
    context = _base_context(settings)
    context.update(
        {
            "account": principal,
            "profile": profile,
            "avatars": sorted(ALLOWED_AVATARS),
            "error": None,
            "saved": request.query_params.get("saved") == "1",
        }
    )
    return templates.TemplateResponse(
        request=request, name="profile_edit.html", context=context
    )


@router.post("/account/profile", response_class=HTMLResponse)
async def update_profile_page(
    request: Request,
    session: SessionDependency,
    settings: SettingsDependency,
) -> Response:
    principal = current_principal(request)
    if principal is None:
        return RedirectResponse("/login?next=/account/profile", status_code=303)
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    values = {key: items[0] for key, items in form.items() if items}
    service = ProfileService(session)
    try:
        service.update(
            principal.learner_id,
            LearnerProfileUpdate(
                display_name=values.get("display_name", ""),
                email=values.get("email") or None,
                avatar=values.get("avatar", "process-explorer"),
            ),
        )
    except (ProfileValidationError, ValidationError) as error:
        profile = service.get(principal.learner_id)
        context = _base_context(settings)
        context.update(
            {
                "account": principal,
                "profile": profile,
                "avatars": sorted(ALLOWED_AVATARS),
                "error": getattr(
                    error, "message", "Dữ liệu hồ sơ không hợp lệ."
                ),
                "saved": False,
                "values": values,
            }
        )
        return templates.TemplateResponse(
            request=request,
            name="profile_edit.html",
            context=context,
            status_code=422,
        )
    return RedirectResponse("/account/profile?saved=1", status_code=303)
