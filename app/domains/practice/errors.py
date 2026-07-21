"""Stable practice-track errors."""

from typing import Any

from app.core.errors import AppError


class PracticeNotFoundError(AppError):
    def __init__(self, day_id: str) -> None:
        super().__init__(
            code="practice_day_not_found",
            message="The requested practice day does not exist.",
            status_code=404,
            details={"day_id": day_id},
        )


class PracticeSubmissionError(AppError):
    def __init__(
        self, message: str, details: dict[str, Any] | None = None, status_code: int = 422
    ) -> None:
        super().__init__(
            code="invalid_practice_submission",
            message=message,
            status_code=status_code,
            details=details,
        )


class PracticeSubmissionNotFoundError(AppError):
    def __init__(self, submission_id: int) -> None:
        super().__init__(
            code="practice_submission_not_found",
            message="The requested practice submission does not exist.",
            status_code=404,
            details={"submission_id": submission_id},
        )


class PracticePersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="practice_persistence_error",
            message="The practice progress could not be saved.",
            status_code=500,
        )
