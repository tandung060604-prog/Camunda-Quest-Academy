"""Curriculum loading and lookup errors."""

from app.core.errors import AppError


class ContentValidationError(Exception):
    def __init__(self, issues: list[str]) -> None:
        self.issues = tuple(issues)
        super().__init__("Content validation failed:\n- " + "\n- ".join(issues))


class CurriculumNotFoundError(AppError):
    def __init__(self, resource: str, identifier: str) -> None:
        super().__init__(
            code="curriculum_not_found",
            message=f"The requested {resource} was not found.",
            status_code=404,
            details={"resource": resource, "identifier": identifier},
        )
