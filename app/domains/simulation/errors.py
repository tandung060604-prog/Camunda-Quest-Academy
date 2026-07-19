"""Readable errors for deliberately limited simulation inputs."""

from typing import Any

from app.core.errors import AppError


class SimulationInputError(AppError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            code="invalid_simulation_input",
            message=message,
            status_code=422,
            details=details,
        )
