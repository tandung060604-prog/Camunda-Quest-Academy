"""Administrator-only aggregate data endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.domains.admin.schemas import AdminDashboardRead
from app.domains.admin.service import AdminService
from app.domains.auth.schemas import AuthPrincipal
from app.domains.curriculum.service import CurriculumService, get_curriculum_service
from app.web.auth_context import require_admin

router = APIRouter(prefix="/api/admin", tags=["administration"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
AdminDependency = Annotated[AuthPrincipal, Depends(require_admin)]


@router.get("/overview", response_model=AdminDashboardRead)
def admin_overview(
    session: SessionDependency,
    curriculum: CurriculumDependency,
    _admin: AdminDependency,
) -> AdminDashboardRead:
    return AdminService(session, curriculum).dashboard()
