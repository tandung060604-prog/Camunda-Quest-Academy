"""Signed-cookie authentication context for server-rendered routes."""

from urllib.parse import urlencode

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import RedirectResponse, Response

from app.core.config import Settings
from app.core.database import Database
from app.domains.auth.schemas import AuthPrincipal
from app.domains.auth.errors import AdminRequiredError, AuthenticationRequiredError
from app.domains.auth.service import AuthService

SESSION_COOKIE_NAME = "camunda_quest_session"


def set_session_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        SESSION_COOKIE_NAME,
        token,
        max_age=settings.auth_session_hours * 60 * 60,
        httponly=True,
        secure=settings.environment.lower() == "production",
        samesite="lax",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        SESSION_COOKIE_NAME,
        httponly=True,
        samesite="lax",
        path="/",
    )


def current_principal(request: Request) -> AuthPrincipal | None:
    value = getattr(request.state, "principal", None)
    return value if isinstance(value, AuthPrincipal) else None


def require_admin(request: Request) -> AuthPrincipal:
    principal = current_principal(request)
    if principal is None:
        raise AuthenticationRequiredError()
    if not principal.is_admin:
        raise AdminRequiredError()
    return principal


def _learner_id_from_web_path(path: str) -> str | None:
    parts = [part for part in path.split("/") if part]
    if len(parts) >= 2 and parts[0] == "learners":
        return parts[1]
    return None


class LocalAuthenticationMiddleware(BaseHTTPMiddleware):
    """Resolve the current account and protect account-bound learner pages."""

    def __init__(self, app: object, database: Database, settings: Settings) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self.database = database
        self.settings = settings

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        database = getattr(request.app.state, "database", self.database)
        with database.session_factory() as session:
            service = AuthService(session, self.settings)
            principal = service.principal_from_session(
                request.cookies.get(SESSION_COOKIE_NAME)
            )
            request.state.principal = principal
            learner_id = _learner_id_from_web_path(request.url.path)
            if learner_id:
                account = service.account_for_learner(learner_id)
                if account is not None and principal is None:
                    target = request.url.path
                    if request.url.query:
                        target = f"{target}?{request.url.query}"
                    return RedirectResponse(
                        url=f"/login?{urlencode({'next': target})}",
                        status_code=303,
                    )
                if (
                    account is not None
                    and principal is not None
                    and principal.learner_id != learner_id
                    and not principal.is_admin
                ):
                    return Response("Forbidden", status_code=403)
        return await call_next(request)
