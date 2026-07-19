"""Learning playground page for the local simulation APIs."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.domains.simulation.service import SimulationService
from app.integrations.camunda.client import CamundaClient

router = APIRouter(tags=["simulation pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/playground", response_class=HTMLResponse)
def playground(request: Request, settings: SettingsDependency) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="playground.html",
        context={
            "app_name": settings.app_name,
            "operating_mode": settings.operating_mode,
            "trainer": SimulationService().bpmn_elements(),
            "camunda_health": CamundaClient(settings).health(),
        },
    )
