"""Public content-only project showcase pages."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.domains.projects.content import get_ocr_project_showcase

router = APIRouter(tags=["project showcase pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/projects/ocr-bank-card-opening", response_class=HTMLResponse)
def ocr_bank_card_project(
    request: Request,
    settings: SettingsDependency,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="project_ocr.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
            "content_locale": "vi",
            "project": get_ocr_project_showcase(),
        },
    )
