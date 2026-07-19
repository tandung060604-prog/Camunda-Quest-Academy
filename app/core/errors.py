"""Stable application and request-validation error responses."""

from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base error carrying the public API error contract."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}

    def payload(self) -> dict[str, dict[str, Any]]:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            }
        }


async def app_error_handler(_request: Request, error: Exception) -> JSONResponse:
    """Render a domain error using the stable JSON contract."""
    if not isinstance(error, AppError):
        raise error
    return JSONResponse(status_code=error.status_code, content=error.payload())


async def request_validation_error_handler(
    _request: Request,
    error: Exception,
) -> JSONResponse:
    """Normalize FastAPI transport validation errors."""
    if not isinstance(error, RequestValidationError):
        raise error
    public_errors = [
        {
            "location": ".".join(str(part) for part in item["loc"]),
            "message": item["msg"],
            "type": item["type"],
        }
        for item in error.errors()
    ]
    payload = {
        "error": {
            "code": "request_validation_error",
            "message": "The request payload is invalid.",
            "details": {"errors": public_errors},
        }
    }
    return JSONResponse(status_code=422, content=payload)
