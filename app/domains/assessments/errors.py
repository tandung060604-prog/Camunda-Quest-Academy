"""Stable public errors for assessment operations."""

from typing import Any

from app.core.errors import AppError


class AssessmentValidationError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            code="invalid_assessment_submission",
            message=message,
            status_code=422,
            details=details,
        )


class AssessmentPersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="assessment_persistence_error",
            message="The assessment result could not be saved.",
            status_code=500,
        )
