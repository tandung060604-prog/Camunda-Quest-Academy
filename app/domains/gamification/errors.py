"""Gamification and progression errors."""

from app.core.errors import AppError


class ContentLockedError(AppError):
    def __init__(self, content_id: str, required_module_id: str) -> None:
        super().__init__(
            code="content_locked",
            message="Complete the prerequisite module before opening this content.",
            status_code=409,
            details={
                "content_id": content_id,
                "required_module_id": required_module_id,
            },
        )


class GamificationPersistenceError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="gamification_persistence_error",
            message="Learning progress could not be saved.",
            status_code=500,
        )


class CultivationGateError(AppError):
    def __init__(self, realm_number: int) -> None:
        super().__init__(
            code="cultivation_gate_not_ready",
            message="Complete every cultivation requirement before breaking through.",
            status_code=409,
            details={"current_realm_number": realm_number},
        )
