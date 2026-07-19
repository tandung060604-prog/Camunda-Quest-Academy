"""Minimal learner-facing home page."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.config import PROJECT_ROOT, Settings, get_settings

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/", response_class=HTMLResponse)
def home(request: Request, settings: SettingsDependency) -> HTMLResponse:
    """Render the usable local application shell."""
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
        },
    )
