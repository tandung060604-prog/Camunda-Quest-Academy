"""Stable capstone submission errors."""

from typing import Any

from app.core.errors import AppError


class CapstoneSubmissionError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            code="invalid_capstone_submission",
            message=message,
            status_code=422,
            details=details,
        )


class CapstoneMilestoneNotFoundError(AppError):
    def __init__(self, milestone: str) -> None:
        super().__init__(
            code="capstone_milestone_not_found",
            message="The capstone milestone was not found.",
            status_code=404,
            details={"milestone": milestone},
        )


class CapstonePersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="capstone_persistence_error",
            message="The capstone result could not be saved.",
            status_code=500,
        )
