"""Application health endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings

router = APIRouter(prefix="/api", tags=["system"])
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/health")
def read_health(settings: SettingsDependency) -> dict[str, str]:
    """Report local application availability without probing optional Camunda."""
    return {"status": "ok", "mode": settings.operating_mode}
