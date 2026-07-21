"""Server-rendered learner practice and administrator review pages."""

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
from app.domains.practice.errors import PracticeNotFoundError, PracticeSubmissionError
from app.domains.practice.schemas import (
    EvidenceReference,
    PracticeReviewCreate,
    PracticeSubmissionCreate,
)
from app.domains.practice.service import PracticeService
from app.web.auth_context import current_principal

router = APIRouter(tags=["practice pages"])
templates = Jinja2Templates(directory=PROJECT_ROOT / "app" / "web" / "templates")
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]
Locale = Literal["vi", "en"]


def _context(settings: Settings, locale: Locale) -> dict[str, object]:
    return {
        "app_name": settings.app_name,
        "operating_mode": settings.operating_mode,
        "content_locale": locale,
    }


@router.get(
    "/learners/{learner_id}/practice/14-day",
    response_class=HTMLResponse,
)
def practice_overview(
    request: Request,
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    context = _context(settings, locale)
    context.update(
        {
            "learner_id": learner_id,
            "track": PracticeService(session, curriculum).learner_track(learner_id),
        }
    )
    return templates.TemplateResponse(
        request=request,
        name="practice_track.html",
        context=context,
    )


@router.get(
    "/learners/{learner_id}/practice/14-day/{day_id}",
    response_class=HTMLResponse,
)
def practice_day(
    request: Request,
    learner_id: str,
    day_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> HTMLResponse:
    track = PracticeService(session, curriculum).learner_track(learner_id)
    day = next((item for item in track.days if item.id == day_id), None)
    if day is None:
        raise PracticeNotFoundError(day_id)
    context = _context(settings, locale)
    context.update(
        {
            "learner_id": learner_id,
            "track": track,
            "day": day,
            "error": None,
            "values": {},
        }
    )
    return templates.TemplateResponse(
        request=request,
        name="practice_day.html",
        context=context,
    )


@router.post(
    "/learners/{learner_id}/practice/14-day/{day_id}/submit",
    response_class=HTMLResponse,
)
async def submit_practice_day_page(
    request: Request,
    learner_id: str,
    day_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> Response:
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    values = {key: items[0] for key, items in form.items() if items}
    service = PracticeService(session, curriculum)
    try:
        references = [
            EvidenceReference(
                label=values.get(f"evidence_label_{index}", ""),
                url=values.get(f"evidence_url_{index}", ""),
            )
            for index in range(1, 4)
            if values.get(f"evidence_label_{index}")
            or values.get(f"evidence_url_{index}")
        ]
        payload = PracticeSubmissionCreate(
            summary=values.get("summary", ""),
            evidence_references=references,
        )
        service.submit(learner_id, day_id, payload)
    except (ValidationError, PracticeSubmissionError) as error:
        track = service.learner_track(learner_id)
        day = next((item for item in track.days if item.id == day_id), None)
        if day is None:
            raise PracticeNotFoundError(day_id)
        context = _context(settings, locale)
        context.update(
            {
                "learner_id": learner_id,
                "track": track,
                "day": day,
                "error": getattr(
                    error,
                    "message",
                    (
                        "Tóm tắt hoặc bằng chứng chưa đúng định dạng."
                        if locale == "vi"
                        else "The summary or evidence references are invalid."
                    ),
                ),
                "values": values,
            }
        )
        return templates.TemplateResponse(
            request=request,
            name="practice_day.html",
            context=context,
            status_code=422,
        )
    return RedirectResponse(
        f"/learners/{learner_id}/practice/14-day/{day_id}?locale={locale}",
        status_code=303,
    )


@router.get("/admin/practice-submissions", response_class=HTMLResponse)
def admin_practice_queue(
    request: Request,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> Response:
    principal = current_principal(request)
    if principal is None:
        return RedirectResponse(
            "/login?next=/admin/practice-submissions", status_code=303
        )
    if not principal.is_admin:
        context = _context(settings, locale)
        context["message"] = (
            "Bạn cần tài khoản quản trị để duyệt bài thực hành."
            if locale == "vi"
            else "An administrator account is required to review practice work."
        )
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context=context,
            status_code=403,
        )
    context = _context(settings, locale)
    context.update(
        {
            "admin": principal,
            "submissions": PracticeService(session, curriculum).review_queue(),
            "error": None,
        }
    )
    return templates.TemplateResponse(
        request=request,
        name="admin_practice.html",
        context=context,
    )


@router.post(
    "/admin/practice-submissions/{submission_id}/review",
    response_class=HTMLResponse,
)
async def admin_review_practice_page(
    request: Request,
    submission_id: int,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
    locale: Locale = "vi",
) -> Response:
    principal = current_principal(request)
    if principal is None:
        return RedirectResponse(
            "/login?next=/admin/practice-submissions", status_code=303
        )
    if not principal.is_admin:
        context = _context(settings, locale)
        context["message"] = (
            "Bạn cần tài khoản quản trị để duyệt bài thực hành."
            if locale == "vi"
            else "An administrator account is required to review practice work."
        )
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context=context,
            status_code=403,
        )
    form = parse_qs((await request.body()).decode("utf-8"), keep_blank_values=True)
    values = {key: items[0] for key, items in form.items() if items}
    service = PracticeService(session, curriculum)
    try:
        review = PracticeReviewCreate(
            decision=values.get("decision", ""),  # type: ignore[arg-type]
            score=int(values.get("score", "-1")),
            feedback=values.get("feedback", ""),
        )
        service.review(submission_id, principal.account_id, review)
    except (ValueError, ValidationError, PracticeSubmissionError) as error:
        context = _context(settings, locale)
        context.update(
            {
                "admin": principal,
                "submissions": service.review_queue(),
                "error": getattr(
                    error,
                    "message",
                    (
                        "Quyết định, điểm hoặc feedback chưa hợp lệ."
                        if locale == "vi"
                        else "The decision, score, or feedback is invalid."
                    ),
                ),
            }
        )
        return templates.TemplateResponse(
            request=request,
            name="admin_practice.html",
            context=context,
            status_code=422,
        )
    return RedirectResponse(
        f"/admin/practice-submissions?locale={locale}", status_code=303
    )
