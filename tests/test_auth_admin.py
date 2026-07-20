"""Local login, profile continuity, and protected administrator insights."""

from fastapi import FastAPI
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import Database
from app.domains.auth.models import AuthAccount
from app.domains.auth.service import AuthService
from tests.test_profiles import request


def register_learner(
    application: FastAPI,
    *,
    username: str = "signed.learner",
    password: str = "localpass123",
    display_name: str = "Signed Learner",
):  # type: ignore[no-untyped-def]
    response = request(
        application,
        "POST",
        "/onboarding",
        content=(
            f"username={username}&password={password}&display_name={display_name}"
            "&email=&avatar=process-explorer"
        ),
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )
    assert response.status_code == 303
    learner_id = response.headers["location"].split("/")[2]
    return learner_id, response.cookies


def test_registration_login_logout_and_profile_continuity(
    test_app: FastAPI,
    database: Database,
) -> None:
    learner_id, cookies = register_learner(test_app)

    dashboard = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/dashboard",
        cookies=cookies,
    )
    assert dashboard.status_code == 200
    assert "Signed Learner" in dashboard.text

    logged_out = request(
        test_app,
        "POST",
        "/logout",
        cookies=cookies,
        follow_redirects=False,
    )
    assert logged_out.status_code == 303
    protected = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/dashboard",
        follow_redirects=False,
    )
    assert protected.status_code == 303
    assert protected.headers["location"].startswith("/login?")

    login = request(
        test_app,
        "POST",
        "/login",
        content="username=signed.learner&password=localpass123&next=",
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )
    assert login.status_code == 303
    assert login.headers["location"] == f"/learners/{learner_id}/dashboard"

    updated = request(
        test_app,
        "POST",
        "/account/profile",
        content=(
            "display_name=Persistent+Learner&email=persistent%40example.com"
            "&avatar=workflow-builder"
        ),
        headers={"content-type": "application/x-www-form-urlencoded"},
        cookies=login.cookies,
        follow_redirects=False,
    )
    assert updated.status_code == 303
    profile = request(test_app, "GET", f"/api/profiles/{learner_id}").json()
    assert profile["display_name"] == "Persistent Learner"
    assert profile["email"] == "persistent@example.com"

    with database.session_factory() as session:
        account = session.scalar(
            select(AuthAccount).where(AuthAccount.username == "signed.learner")
        )
        assert account is not None
        assert "localpass123" not in account.password_hash


def test_duplicate_login_and_tampered_cookie_are_rejected(
    test_app: FastAPI,
    database: Database,
) -> None:
    learner_id, cookies = register_learner(
        test_app,
        username="unique.learner",
        display_name="Unique Learner",
    )
    duplicate = request(
        test_app,
        "POST",
        "/onboarding",
        content=(
            "username=unique.learner&password=anotherpass123"
            "&display_name=Duplicate&email=&avatar=process-explorer"
        ),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert duplicate.status_code == 422
    assert "Tên đăng nhập đã được sử dụng" in duplicate.text

    bad_login = request(
        test_app,
        "POST",
        "/login",
        content="username=unique.learner&password=wrong-password&next=",
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert bad_login.status_code == 401
    assert "không đúng" in bad_login.text

    token = cookies.get("camunda_quest_session")
    assert token is not None
    tampered = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/dashboard",
        cookies={"camunda_quest_session": f"{token}tampered"},
        follow_redirects=False,
    )
    assert tampered.status_code == 303
    assert tampered.headers["location"].startswith("/login?")

    with database.session_factory() as session:
        rotated = AuthService(session, get_settings()).rotate_password(
            username="unique.learner",
            password="rotatedpass123",
        )
        assert rotated.role == "learner"
        assert rotated.learner_id == learner_id
    rotated_login = request(
        test_app,
        "POST",
        "/login",
        content="username=unique.learner&password=rotatedpass123&next=",
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )
    assert rotated_login.status_code == 303


def test_admin_can_study_all_regions_and_view_protected_insights(
    test_app: FastAPI,
    database: Database,
) -> None:
    learner_id, learner_cookies = register_learner(
        test_app,
        username="ordinary.learner",
        display_name="Ordinary Learner",
    )
    with database.session_factory() as session:
        admin = AuthService(session, get_settings()).create_or_update_admin(
            username="admin.test",
            password="adminpass123",
            display_name="Test Administrator",
        )
        admin_learner_id = admin.learner_id

    learner_admin_page = request(
        test_app,
        "GET",
        "/admin",
        cookies=learner_cookies,
    )
    assert learner_admin_page.status_code == 403
    learner_admin_api = request(
        test_app,
        "GET",
        "/api/admin/overview",
        cookies=learner_cookies,
    )
    assert learner_admin_api.status_code == 403
    assert learner_admin_api.json()["error"]["code"] == "admin_required"

    login = request(
        test_app,
        "POST",
        "/login",
        content="username=admin.test&password=adminpass123&next=",
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )
    assert login.status_code == 303
    assert login.headers["location"] == "/admin"

    dashboard = request(test_app, "GET", "/admin", cookies=login.cookies)
    assert dashboard.status_code == 200
    assert "Bảng xếp hạng XP" in dashboard.text
    assert "Ordinary Learner" in dashboard.text
    assert "Test Administrator" in dashboard.text

    overview = request(
        test_app,
        "GET",
        "/api/admin/overview",
        cookies=login.cookies,
    )
    assert overview.status_code == 200
    assert overview.json()["summary"]["total_profiles"] == 2
    assert overview.json()["leaderboard"][0]["rank"] == 1

    progress = request(
        test_app,
        "GET",
        f"/api/learners/{admin_learner_id}/progress",
    )
    assert progress.status_code == 200
    assert all(not module["locked"] for module in progress.json()["modules"])
    advanced_lesson = request(
        test_app,
        "GET",
        (
            "/lessons/migration-production-readiness"
            f"?learner_id={admin_learner_id}"
        ),
        cookies=login.cookies,
    )
    assert advanced_lesson.status_code == 200
    assert learner_id != admin_learner_id
