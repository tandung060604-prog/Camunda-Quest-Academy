"""Bootstrap endpoint integration tests."""

import asyncio

import httpx
import pytest

from app.core.config import PROJECT_ROOT, get_settings
from app.main import app


async def _get(path: str) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        return await client.get(path)


def test_health_reports_simulation_mode() -> None:
    response = asyncio.run(_get("/api/health"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": "simulation"}


def test_home_page_is_available() -> None:
    response = asyncio.run(_get("/"))

    assert response.status_code == 200
    assert "Camunda Quest Academy" in response.text
    assert "Camunda 7" in response.text
    assert "không phải chứng chỉ chính thức" in response.text


def test_default_database_path_stays_under_var() -> None:
    assert get_settings().database_path == (PROJECT_ROOT / "var" / "app.db").resolve()


def test_live_mode_is_not_claimed_without_an_adapter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CAMUNDA_QUEST_SIMULATION_MODE", "false")
    get_settings.cache_clear()
    try:
        assert get_settings().operating_mode == "disabled"
    finally:
        get_settings.cache_clear()
