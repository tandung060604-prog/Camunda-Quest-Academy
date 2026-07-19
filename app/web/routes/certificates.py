"""Server-rendered final assessment and certificate pages."""

from typing import Annotated
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.core.database import get_session
from app.domains.certificates.assessment import FinalAssessmentService
from app.domains.certificates.boss import BossChallengeService
from app.domains.certificates.errors import CertificateIneligibleError
from app.domains.certificates.schemas import FinalAssessmentSubmission
from app.domains.certificates.service import CertificateService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(tags=["assessment and certificate pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]


def _base(settings: Settings) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
    }


@router.get("/learners/{learner_id}/assessment", response_class=HTMLResponse)
def assessment_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    context = _base(settings)
    context.update(
        {
            "learner_id": learner_id,
            "assessment": FinalAssessmentService(session, curriculum).read(learner_id),
            "result": None,
            "error": None,
        }
    )
    return templates.TemplateResponse(
        request=request, name="assessment.html", context=context
    )


@router.get("/learners/{learner_id}/boss-challenges", response_class=HTMLResponse)
def boss_challenge_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    context = _base(settings)
    context.update(
        {
            "learner_id": learner_id,
            "bosses": BossChallengeService(session, curriculum).read(learner_id),
            "result": None,
        }
    )
    return templates.TemplateResponse(
        request=request, name="boss_challenges.html", context=context
    )


@router.post(
    "/learners/{learner_id}/boss-challenges/{challenge_id}/submit",
    response_class=HTMLResponse,
)
async def submit_boss_challenge_page(
    request: Request,
    learner_id: str,
    challenge_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    answers = {
        key.removeprefix("answer__"): values[0]
        for key, values in form.items()
        if key.startswith("answer__") and values
    }
    service = BossChallengeService(session, curriculum)
    result = service.submit(
        learner_id, challenge_id, FinalAssessmentSubmission(answers=answers)
    )
    context = _base(settings)
    context.update(
        {
            "learner_id": learner_id,
            "bosses": service.read(learner_id),
            "result": result,
        }
    )
    return templates.TemplateResponse(
        request=request, name="boss_challenges.html", context=context
    )


@router.post(
    "/learners/{learner_id}/assessment/submit",
    response_class=HTMLResponse,
)
async def submit_assessment_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    answers = {
        key.removeprefix("answer__"): values[0]
        for key, values in form.items()
        if key.startswith("answer__") and values
    }
    service = FinalAssessmentService(session, curriculum)
    result = service.submit(learner_id, FinalAssessmentSubmission(answers=answers))
    context = _base(settings)
    context.update(
        {
            "learner_id": learner_id,
            "assessment": service.read(learner_id),
            "result": result,
            "error": None,
        }
    )
    return templates.TemplateResponse(
        request=request, name="assessment.html", context=context
    )


@router.post("/learners/{learner_id}/certificates", response_class=HTMLResponse)
def issue_certificate_page(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    context = _base(settings)
    try:
        context["certificate"] = CertificateService(
            session, curriculum, settings
        ).issue(learner_id)
        context["error"] = None
        status_code = 200
    except CertificateIneligibleError as error:
        context["certificate"] = None
        context["error"] = error.message
        context["blockers"] = error.details["blockers"]
        status_code = 409
    return templates.TemplateResponse(
        request=request,
        name="certificate.html",
        context=context,
        status_code=status_code,
    )


@router.get("/certificates/{certificate_code}/verify", response_class=HTMLResponse)
def verification_page(
    request: Request,
    certificate_code: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> HTMLResponse:
    context = _base(settings)
    context["verification"] = CertificateService(session, curriculum, settings).verify(
        certificate_code
    )
    return templates.TemplateResponse(
        request=request,
        name="verification.html",
        context=context,
    )
