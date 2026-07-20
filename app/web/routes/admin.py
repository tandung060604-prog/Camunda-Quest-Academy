"""Protected local administrator dashboard page."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.admin.service import AdminService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.web.auth_context import current_principal

router = APIRouter(tags=["administration pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/admin", response_class=HTMLResponse)
def admin_dashboard(
    request: Request,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> Response:
    principal = current_principal(request)
    if principal is None:
        return RedirectResponse("/login?next=/admin", status_code=303)
    if not principal.is_admin:
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={
                "app_name": settings.app_name,
                "operating_mode": settings.operating_mode,
                "message": "Bạn cần tài khoản quản trị để mở trang này.",
            },
            status_code=403,
        )
    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
            "admin": principal,
            "data": AdminService(session, curriculum).dashboard(),
        },
    )
