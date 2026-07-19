"""Server-rendered capstone workspace."""

import json
from json import JSONDecodeError
from typing import Annotated
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.capstone.errors import CapstoneSubmissionError
from app.domains.capstone.service import CapstoneService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(tags=["capstone pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]


def _context(
    settings: Settings,
    learner_id: str,
    service: CapstoneService,
) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
        "learner_id": learner_id,
        "capstone": service.read(learner_id),
        "result": None,
        "error": None,
    }


@router.get("/learners/{learner_id}/capstone", response_class=HTMLResponse)
def capstone_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    service = CapstoneService(session, curriculum)
    return templates.TemplateResponse(
        request=request,
        name="capstone.html",
        context=_context(settings, learner_id, service),
    )


@router.post(
    "/learners/{learner_id}/capstone/{milestone}/submit",
    response_class=HTMLResponse,
)
async def submit_capstone_page(
    request: Request,
    learner_id: str,
    milestone: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    submission_values = form.get("submission_json", ["{}"])
    submission_json = submission_values[0]
    service = CapstoneService(session, curriculum)
    try:
        submission = json.loads(submission_json)
        if not isinstance(submission, dict):
            raise ValueError
        result = service.submit(learner_id, milestone, submission)
        context = _context(settings, learner_id, service)
        context["result"] = result
        status_code = 200
    except (JSONDecodeError, ValueError):
        context = _context(settings, learner_id, service)
        context["error"] = "Submission must be one valid JSON object."
        status_code = 422
    except CapstoneSubmissionError as error:
        context = _context(settings, learner_id, service)
        context["error"] = error.message
        status_code = 422
    return templates.TemplateResponse(
        request=request,
        name="capstone.html",
        context=context,
        status_code=status_code,
    )


@router.post("/learners/{learner_id}/capstone/validate", response_class=HTMLResponse)
def validate_capstone_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    service = CapstoneService(session, curriculum)
    context = _context(settings, learner_id, service)
    context["validation"] = service.validate(learner_id)
    return templates.TemplateResponse(
        request=request,
        name="capstone.html",
        context=context,
    )
