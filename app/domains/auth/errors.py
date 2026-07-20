"""Stable local authentication errors."""

from app.core.errors import AppError


class InvalidRegistrationError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code="invalid_registration",
            message=message,
            status_code=422,
        )


class UsernameConflictError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="username_conflict",
            message="The username is already in use.",
            status_code=409,
        )


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="invalid_credentials",
            message="The username or password is incorrect.",
            status_code=401,
        )


class AuthenticationRequiredError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="authentication_required",
            message="Sign in to continue.",
            status_code=401,
        )


class AdminRequiredError(AppError):
    def __init__(self) -> None:
        super().__init__(
            code="admin_required",
            message="Administrator access is required.",
            status_code=403,
        )
