"""Learner profile API, page, and transaction tests."""

import asyncio
from typing import Any

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import func, select

from app.core.database import Database
from app.domains.profiles.models import LearnerProfile
from app.domains.profiles.repository import ProfileRepository
from app.domains.profiles.schemas import LearnerProfileCreate
from app.domains.profiles.service import ProfileService


async def _request(
    application: FastAPI,
    method: str,
    path: str,
    **kwargs: Any,
) -> httpx.Response:
    cookies = kwargs.pop("cookies", None)
    transport = httpx.ASGITransport(app=application)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
        cookies=cookies,
    ) as client:
        return await client.request(method, path, **kwargs)


def request(
    application: FastAPI,
    method: str,
    path: str,
    **kwargs: Any,
) -> httpx.Response:
    return asyncio.run(_request(application, method, path, **kwargs))


def test_create_retrieve_update_profile(
    test_app: FastAPI,
    database: Database,
) -> None:
    created = request(
        test_app,
        "POST",
        "/api/profiles",
        json={
            "display_name": "  Lan   Anh  ",
            "email": "LAN@EXAMPLE.COM",
            "avatar": "process-explorer",
        },
    )

    assert created.status_code == 201
    profile = created.json()
    assert profile["display_name"] == "Lan Anh"
    assert profile["email"] == "lan@example.com"
    assert database.path.exists()

    retrieved = request(test_app, "GET", f"/api/profiles/{profile['id']}")
    assert retrieved.status_code == 200
    assert retrieved.json()["id"] == profile["id"]
    assert retrieved.json()["display_name"] == profile["display_name"]

    updated = request(
        test_app,
        "PATCH",
        f"/api/profiles/{profile['id']}",
        json={"avatar": "workflow-builder", "email": None},
    )
    assert updated.status_code == 200
    assert updated.json()["avatar"] == "workflow-builder"
    assert updated.json()["email"] is None


def test_onboarding_redirects_to_learner_dashboard(test_app: FastAPI) -> None:
    response = request(
        test_app,
        "POST",
        "/onboarding",
        content=(
            "username=minh.khoa&password=localpass123&display_name=Minh+Khoa"
            "&email=&avatar=bpmn-apprentice"
        ),
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )

    assert response.status_code == 303
    dashboard = request(
        test_app,
        "GET",
        response.headers["location"],
        cookies=response.cookies,
    )
    assert dashboard.status_code == 200
    assert "Minh Khoa" in dashboard.text
    assert 'data-cultivation-realm="Khai Mạch"' in dashboard.text


def test_profile_errors_use_stable_contract(test_app: FastAPI) -> None:
    missing = request(test_app, "GET", "/api/profiles/missing")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "profile_not_found"

    invalid = request(
        test_app,
        "POST",
        "/api/profiles",
        json={"display_name": "   ", "email": "not-an-email"},
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_profile"

    invalid_form = request(
        test_app,
        "POST",
        "/onboarding",
        content=(
            "username=invalid.form&password=localpass123&display_name="
            f"{'x' * 81}&email=&avatar=process-explorer"
        ),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert invalid_form.status_code == 422
    assert "Dữ liệu hồ sơ hoặc tài khoản không hợp lệ" in invalid_form.text


def test_profile_creation_rolls_back_when_stats_fail(
    database: Database,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_stats(_repository: ProfileRepository, _stats: object) -> None:
        raise RuntimeError("forced stats failure")

    monkeypatch.setattr(ProfileRepository, "add_stats", fail_stats)
    with database.session_factory() as session:
        with pytest.raises(RuntimeError, match="forced stats failure"):
            ProfileService(session).create(
                LearnerProfileCreate(display_name="Rollback Learner")
            )

    with database.session_factory() as session:
        count = session.scalar(select(func.count()).select_from(LearnerProfile))
    assert count == 0
