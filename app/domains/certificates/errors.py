"""Stable final-assessment and certificate errors."""

from typing import Any

from app.core.errors import AppError


class FinalAssessmentSubmissionError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            code="invalid_final_assessment_submission",
            message=message,
            status_code=422,
            details=details,
        )


class BossChallengeSubmissionError(AppError):
    def __init__(self, message: str, details: dict[str, object] | None = None) -> None:
        super().__init__(
            code="invalid_boss_challenge_submission",
            message=message,
            status_code=422,
            details=details,
        )


class CertificateIneligibleError(AppError):
    def __init__(self, blockers: list[str]) -> None:
        super().__init__(
            code="certificate_ineligible",
            message="The learner has not met every certificate requirement.",
            status_code=409,
            details={"blockers": blockers},
        )


class CertificateNotFoundError(AppError):
    def __init__(self, certificate_code: str) -> None:
        super().__init__(
            code="certificate_not_found",
            message="The certificate was not found.",
            status_code=404,
            details={"certificate_code": certificate_code},
        )


class CertificateNotValidError(AppError):
    def __init__(self, certificate_code: str, status: str) -> None:
        super().__init__(
            code="certificate_not_valid",
            message="Only a valid certificate PDF can be downloaded.",
            status_code=409,
            details={"certificate_code": certificate_code, "status": status},
        )


class CertificatePersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="certificate_persistence_error",
            message="The certificate could not be issued.",
            status_code=500,
        )


class CertificateConfigurationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="certificate_configuration_error",
            message="Configure a certificate secret with at least 16 characters.",
            status_code=503,
        )
