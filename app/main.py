"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import mimetypes

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles

from app.api.routes.assessments import router as assessments_router
from app.api.routes.admin import router as admin_router
from app.api.routes.capstone import router as capstone_router
from app.api.routes.camunda import router as camunda_router
from app.api.routes.certificates import router as certificates_router
from app.api.routes.curriculum import router as curriculum_router
from app.api.routes.gamification import router as gamification_router
from app.api.routes.health import router as health_router
from app.api.routes.profiles import router as profiles_router
from app.api.routes.practice import router as practice_router
from app.api.routes.simulation import router as simulation_router
from app.core.config import PROJECT_ROOT, get_settings
from app.core.database import get_database
from app.core.errors import (
    AppError,
    app_error_handler,
    request_validation_error_handler,
)
from app.web.routes.assessments import router as assessment_page_router
from app.web.routes.admin import router as admin_page_router
from app.web.routes.auth import router as auth_page_router
from app.web.routes.capstone import router as capstone_page_router
from app.web.routes.certificates import router as certificates_page_router
from app.web.routes.curriculum import router as curriculum_page_router
from app.web.routes.gamification import router as gamification_page_router
from app.web.routes.home import router as home_router
from app.web.routes.learners import router as learners_router
from app.web.routes.practice import router as practice_page_router
from app.web.routes.projects import router as project_page_router
from app.web.routes.simulation import router as simulation_page_router
from app.web.auth_context import LocalAuthenticationMiddleware


def create_app() -> FastAPI:
    """Create the single-process local learning application."""
    settings = get_settings()
    database = get_database()

    @asynccontextmanager
    async def lifespan(_application: FastAPI) -> AsyncIterator[None]:
        database.create_schema()
        try:
            yield
        finally:
            database.dispose()

    application = FastAPI(
        title=settings.app_name,
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )
    application.state.database = database
    application.add_middleware(
        LocalAuthenticationMiddleware,
        database=database,
        settings=settings,
    )
    application.add_exception_handler(AppError, app_error_handler)
    application.add_exception_handler(
        RequestValidationError,
        request_validation_error_handler,
    )
    mimetypes.add_type("image/webp", ".webp")
    mimetypes.add_type("font/ttf", ".ttf")
    application.mount(
        "/static",
        StaticFiles(directory=PROJECT_ROOT / "app" / "web" / "static"),
        name="static",
    )
    application.include_router(home_router)
    application.include_router(auth_page_router)
    application.include_router(admin_page_router)
    application.include_router(learners_router)
    application.include_router(practice_page_router)
    application.include_router(project_page_router)
    application.include_router(curriculum_page_router)
    application.include_router(assessment_page_router)
    application.include_router(gamification_page_router)
    application.include_router(capstone_page_router)
    application.include_router(certificates_page_router)
    application.include_router(simulation_page_router)
    application.include_router(health_router)
    application.include_router(admin_router)
    application.include_router(profiles_router)
    application.include_router(practice_router)
    application.include_router(curriculum_router)
    application.include_router(assessments_router)
    application.include_router(gamification_router)
    application.include_router(simulation_router)
    application.include_router(capstone_router)
    application.include_router(certificates_router)
    application.include_router(camunda_router)
    return application


app = create_app()
