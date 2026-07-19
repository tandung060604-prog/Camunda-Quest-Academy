"""Final assessment, eligibility, certificate, PDF, and verification APIs."""

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_session
from app.domains.certificates.assessment import FinalAssessmentService
from app.domains.certificates.boss import BossChallengeService
from app.domains.certificates.schemas import (
    CertificateRead,
    CertificateVerificationRead,
    BossChallengeAttemptRead,
    BossChallengeListRead,
    EligibilityRead,
    FinalAssessmentAttemptRead,
    FinalAssessmentSubmission,
)
from app.domains.certificates.service import CertificateService
from app.domains.curriculum.service import CurriculumService, get_curriculum_service

router = APIRouter(prefix="/api", tags=["assessment and certificates"])
SessionDependency = Annotated[Session, Depends(get_session)]
CurriculumDependency = Annotated[CurriculumService, Depends(get_curriculum_service)]
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/learners/{learner_id}/assessment", response_model=EligibilityRead)
def read_assessment(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> EligibilityRead:
    return FinalAssessmentService(session, curriculum).read(learner_id)


@router.post(
    "/learners/{learner_id}/assessment/submit",
    response_model=FinalAssessmentAttemptRead,
)
def submit_assessment(
    learner_id: str,
    payload: FinalAssessmentSubmission,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> FinalAssessmentAttemptRead:
    return FinalAssessmentService(session, curriculum).submit(learner_id, payload)


@router.post("/learners/{learner_id}/certificates", response_model=CertificateRead)
def issue_certificate(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> CertificateRead:
    return CertificateService(session, curriculum, settings).issue(learner_id)


@router.get("/certificates/{certificate_code}", response_model=CertificateRead)
def read_certificate(
    certificate_code: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> CertificateRead:
    return CertificateService(session, curriculum, settings).read(certificate_code)


@router.get(
    "/learners/{learner_id}/boss-challenges",
    response_model=BossChallengeListRead,
)
def boss_challenges(
    learner_id: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> BossChallengeListRead:
    return BossChallengeService(session, curriculum).read(learner_id)


@router.post(
    "/learners/{learner_id}/boss-challenges/{challenge_id}/attempts",
    response_model=BossChallengeAttemptRead,
)
def submit_boss_challenge(
    learner_id: str,
    challenge_id: str,
    payload: FinalAssessmentSubmission,
    session: SessionDependency,
    curriculum: CurriculumDependency,
) -> BossChallengeAttemptRead:
    return BossChallengeService(session, curriculum).submit(
        learner_id, challenge_id, payload
    )


@router.get(
    "/certificates/{certificate_code}/verify",
    response_model=CertificateVerificationRead,
)
def verify_certificate(
    certificate_code: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> CertificateVerificationRead:
    return CertificateService(session, curriculum, settings).verify(certificate_code)


@router.get("/certificates/{certificate_code}/pdf", response_class=FileResponse)
def certificate_pdf(
    certificate_code: str,
    session: SessionDependency,
    curriculum: CurriculumDependency,
    settings: SettingsDependency,
) -> FileResponse:
    path = CertificateService(session, curriculum, settings).pdf_path(certificate_code)
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=f"{certificate_code}.pdf",
    )
