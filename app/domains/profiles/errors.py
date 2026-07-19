"""Public learner profile domain errors."""

from typing import Any

from app.core.errors import AppError


class ProfileValidationError(AppError):
    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(
            code="invalid_profile",
            message=message,
            status_code=422,
            details=details,
        )


class ProfileNotFoundError(AppError):
    def __init__(self, learner_id: str) -> None:
        super().__init__(
            code="profile_not_found",
            message="The learner profile was not found.",
            status_code=404,
            details={"learner_id": learner_id},
        )


class ProfileConflictError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="profile_conflict",
            message="The learner profile conflicts with an existing record.",
            status_code=409,
        )


class ProfilePersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="profile_persistence_error",
            message="The learner profile could not be saved.",
            status_code=500,
        )
