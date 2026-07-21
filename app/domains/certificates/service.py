"""Certificate issuance, HMAC verification, and contained PDF access."""

import hashlib
import hmac
import json
import secrets
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.domains.certificates.eligibility import EligibilityService
from app.domains.certificates.errors import (
    CertificateConfigurationError,
    CertificateIneligibleError,
    CertificateNotFoundError,
    CertificateNotValidError,
    CertificatePersistenceError,
)
from app.domains.certificates.models import Certificate
from app.domains.certificates.pdf import DISCLAIMER, generate_certificate_pdf
from app.domains.certificates.repository import CertificateRepository
from app.domains.certificates.schemas import (
    CertificateRead,
    CertificateVerificationRead,
)
from app.domains.curriculum.service import CurriculumService
from app.domains.gamification.config import LEARNING_TIMEZONE
from app.domains.gamification.service import GamificationService
from app.domains.profiles.errors import ProfileNotFoundError
from app.domains.profiles.models import ActivityEvent, utc_now

COURSE_NAME = "Camunda 7 Workflow Orchestration Foundations"
PROJECT_NAME = "Smart Lab Purchase Approval"
SKILLS = [
    "Process discovery",
    "BPMN design",
    "Variables and forms",
    "Unified EL/JUEL conditions",
    "DMN FEEL",
    "External tasks",
    "Message correlation",
    "Error handling and testing",
]
ASSESSMENT_POLICY_VERSION = "v2-practice-2026-07-20"
LEGACY_ASSESSMENT_POLICY_VERSION = "v1-legacy-lab"


def _timestamp(value: datetime) -> str:
    aware = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    return aware.astimezone(UTC).replace(microsecond=0).isoformat()


def _hash_payload(certificate: Certificate) -> bytes:
    payload = {
        "certificate_code": certificate.certificate_code,
        "classification": certificate.classification,
        "completion_date": certificate.completion_date.isoformat(),
        "course_name": certificate.course_name,
        "final_score": certificate.final_score,
        "issued_at": _timestamp(certificate.issued_at),
        "learner_id": certificate.learner_id,
        "learner_name": certificate.learner_name,
        "project_name": certificate.project_name,
        "skills": json.loads(certificate.skills_json),
    }
    if certificate.assessment_policy_version != LEGACY_ASSESSMENT_POLICY_VERSION:
        payload["assessment_policy_version"] = certificate.assessment_policy_version
    return json.dumps(
        payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")


def verification_hash(certificate: Certificate, secret: str) -> str:
    return hmac.new(
        secret.encode("utf-8"), _hash_payload(certificate), hashlib.sha256
    ).hexdigest()


class CertificateService:
    def __init__(
        self,
        session: Session,
        curriculum: CurriculumService,
        settings: Settings,
    ) -> None:
        self.session = session
        self.curriculum = curriculum
        self.settings = settings
        self.repository = CertificateRepository(session)

    def issue(self, learner_id: str) -> CertificateRead:
        if len(self.settings.certificate_secret) < 16:
            raise CertificateConfigurationError()
        existing = self.repository.certificate_for_learner(learner_id)
        if existing is not None:
            return self._read(existing)
        eligibility = EligibilityService(self.repository, self.curriculum).calculate(
            learner_id
        )
        if not eligibility.eligible or eligibility.classification is None:
            raise CertificateIneligibleError(eligibility.blockers)
        learner = self.repository.learner(learner_id)
        if learner is None:
            raise ProfileNotFoundError(learner_id)
        issued_at = utc_now().replace(microsecond=0)
        code = self._new_code(issued_at)
        certificate = Certificate(
            id=str(uuid4()),
            certificate_code=code,
            learner_id=learner_id,
            learner_name=learner.display_name,
            course_name=COURSE_NAME,
            completion_date=datetime.now(LEARNING_TIMEZONE).date(),
            final_score=eligibility.final_score,
            classification=eligibility.classification,
            skills_json=json.dumps(SKILLS, ensure_ascii=False),
            project_name=PROJECT_NAME,
            assessment_policy_version=ASSESSMENT_POLICY_VERSION,
            issued_at=issued_at,
            verification_hash="",
            status="valid",
            pdf_path=f"{code}.pdf",
        )
        certificate.verification_hash = verification_hash(
            certificate, self.settings.certificate_secret
        )
        final_path = self._pdf_path(certificate.pdf_path)
        temporary_path = final_path.with_suffix(".tmp.pdf")
        try:
            generate_certificate_pdf(
                temporary_path,
                learner_name=certificate.learner_name,
                course_name=certificate.course_name,
                completion_date=certificate.completion_date.isoformat(),
                final_score=certificate.final_score,
                classification=certificate.classification,
                certificate_code=certificate.certificate_code,
                verification_hash=certificate.verification_hash,
                verification_url=self._verification_url(code),
                skills=SKILLS,
                project_name=certificate.project_name,
            )
            temporary_path.replace(final_path)
        except Exception as error:
            temporary_path.unlink(missing_ok=True)
            final_path.unlink(missing_ok=True)
            raise CertificatePersistenceError() from error

        self.session.add(certificate)
        self.session.add(
            ActivityEvent(
                learner_id=learner_id,
                event_type="certificate_issued",
                payload_json=json.dumps({"certificate_code": code}),
            )
        )
        GamificationService(self.session, self.curriculum).refresh_achievements(
            learner_id
        )
        try:
            self.session.commit()
        except SQLAlchemyError as error:
            self.session.rollback()
            final_path.unlink(missing_ok=True)
            raise CertificatePersistenceError() from error
        except Exception:
            self.session.rollback()
            final_path.unlink(missing_ok=True)
            raise
        return self._read(certificate)

    def read(self, certificate_code: str) -> CertificateRead:
        certificate = self.repository.certificate_by_code(certificate_code)
        if certificate is None:
            raise CertificateNotFoundError(certificate_code)
        return self._read(certificate)

    def verify(self, certificate_code: str) -> CertificateVerificationRead:
        certificate = self.repository.certificate_by_code(certificate_code)
        if certificate is None:
            return CertificateVerificationRead(
                certificate_code=certificate_code,
                status="not_found",
                disclaimer=DISCLAIMER,
            )
        expected = verification_hash(certificate, self.settings.certificate_secret)
        status = (
            certificate.status
            if secrets.compare_digest(certificate.verification_hash, expected)
            else "invalid"
        )
        return CertificateVerificationRead(
            certificate_code=certificate_code,
            status=status,  # type: ignore[arg-type]
            learner_name=certificate.learner_name,
            course_name=certificate.course_name,
            completion_date=certificate.completion_date,
            final_score=certificate.final_score,
            classification=certificate.classification,
            project_name=certificate.project_name,
            assessment_policy_version=certificate.assessment_policy_version,
            issued_at=certificate.issued_at,
            disclaimer=DISCLAIMER,
        )

    def pdf_path(self, certificate_code: str) -> Path:
        verification = self.verify(certificate_code)
        if verification.status == "not_found":
            raise CertificateNotFoundError(certificate_code)
        if verification.status != "valid":
            raise CertificateNotValidError(certificate_code, verification.status)
        certificate = self.repository.certificate_by_code(certificate_code)
        if certificate is None:
            raise CertificateNotFoundError(certificate_code)
        path = self._pdf_path(certificate.pdf_path)
        if not path.is_file():
            raise CertificatePersistenceError()
        return path

    def _read(self, certificate: Certificate) -> CertificateRead:
        return CertificateRead(
            certificate_code=certificate.certificate_code,
            learner_id=certificate.learner_id,
            learner_name=certificate.learner_name,
            course_name=certificate.course_name,
            completion_date=certificate.completion_date,
            final_score=certificate.final_score,
            classification=certificate.classification,
            skills=json.loads(certificate.skills_json),
            project_name=certificate.project_name,
            assessment_policy_version=certificate.assessment_policy_version,
            issued_at=certificate.issued_at,
            status=certificate.status,  # type: ignore[arg-type]
            verification_url=self._verification_url(certificate.certificate_code),
        )

    def _pdf_path(self, filename: str) -> Path:
        directory = self.settings.certificate_dir.resolve()
        candidate = (directory / filename).resolve()
        if candidate.parent != directory or candidate.name != filename:
            raise CertificatePersistenceError()
        directory.mkdir(parents=True, exist_ok=True)
        return candidate

    def _verification_url(self, certificate_code: str) -> str:
        return f"{self.settings.certificate_base_url}/certificates/{certificate_code}/verify"

    @staticmethod
    def _new_code(issued_at: datetime) -> str:
        return f"CQA7-{issued_at:%Y%m%d}-{secrets.token_hex(4).upper()}"
