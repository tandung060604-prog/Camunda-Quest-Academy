"""Practice content, prerequisite, admin review, and XP tests."""

from pathlib import Path
import shutil

from fastapi import FastAPI
import pytest

from app.core.config import PROJECT_ROOT
from app.core.config import get_settings
from app.core.database import Database
from app.domains.auth.service import AuthService
from app.domains.curriculum.errors import ContentValidationError
from app.domains.practice.content import load_practice_track
from app.domains.practice.models import PracticeDayProgress
from app.domains.profiles.models import LearnerStats
from tests.test_assessments import create_learner, request


def test_practice_content_rejects_path_escape(tmp_path: Path) -> None:
    copied_practice = tmp_path / "practice"
    shutil.copytree(PROJECT_ROOT / "content" / "practice", copied_practice)
    track_path = copied_practice / "track.yaml"
    track_path.write_text(
        track_path.read_text(encoding="utf-8").replace(
            "days/day-01.md",
            "../outside.md",
        ),
        encoding="utf-8",
    )

    with pytest.raises(ContentValidationError, match="Path escapes content root"):
        load_practice_track(copied_practice)


def submission(day_number: int) -> dict[str, object]:
    return {
        "summary": (
            f"Tôi đã hoàn thành các mục tiêu của Day {day_number}, kiểm tra kết quả "
            "và ghi lại kiến thức cùng bằng chứng có thể truy vết."
        ),
        "evidence_references": [
            {
                "label": f"Day {day_number} proof",
                "url": f"https://github.com/example/camunda-proof/day-{day_number:02d}",
            }
        ],
    }


def admin_cookies(test_app: FastAPI, database: Database) -> object:
    with database.session_factory() as session:
        AuthService(session, get_settings()).create_or_update_admin(
            username="practice.admin",
            password="practicepass123",
            display_name="Practice Mentor",
        )
    login = request(
        test_app,
        "POST",
        "/login",
        content="username=practice.admin&password=practicepass123&next=",
        headers={"content-type": "application/x-www-form-urlencoded"},
        follow_redirects=False,
    )
    assert login.status_code == 303
    return login.cookies


def test_practice_content_and_submission_boundaries(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app, "Practice Learner")
    public = request(
        test_app, "GET", "/api/practice-tracks/camunda-7-14-day"
    )
    assert public.status_code == 200
    assert len(public.json()["days"]) == 14
    assert public.json()["days"][0]["id"] == "day-01"
    assert public.json()["days"][-1]["id"] == "day-14"

    locked = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/day-02/submit",
        json=submission(2),
    )
    assert locked.status_code == 409
    assert locked.json()["error"]["code"] == "invalid_practice_submission"

    unsafe = submission(1)
    references = unsafe["evidence_references"]
    assert isinstance(references, list)
    references[0]["url"] = "http://localhost/proof"
    rejected = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/day-01/submit",
        json=unsafe,
    )
    assert rejected.status_code == 422
    assert rejected.json()["error"]["code"] == "request_validation_error"

    accepted = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/day-01/submit",
        json=submission(1),
    )
    assert accepted.status_code == 201
    assert accepted.json()["status"] == "submitted"
    assert accepted.json()["score"] is None

    self_review = request(
        test_app,
        "POST",
        f"/api/admin/practice-submissions/{accepted.json()['submission_id']}/review",
        json={"decision": "passed", "score": 90, "feedback": "Đạt yêu cầu."},
    )
    assert self_review.status_code == 401
    assert self_review.json()["error"]["code"] == "authentication_required"


def test_admin_review_awards_each_day_and_completion_once(
    test_app: FastAPI,
    database: Database,
) -> None:
    learner_id = create_learner(test_app, "Reviewed Practice Learner")
    cookies = admin_cookies(test_app, database)
    last_submission_id = 0

    for day_number in range(1, 15):
        day_id = f"day-{day_number:02d}"
        submitted = request(
            test_app,
            "POST",
            f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/{day_id}/submit",
            json=submission(day_number),
        )
        assert submitted.status_code == 201
        last_submission_id = int(submitted.json()["submission_id"])
        reviewed = request(
            test_app,
            "POST",
            f"/api/admin/practice-submissions/{last_submission_id}/review",
            json={
                "decision": "passed",
                "score": 90,
                "feedback": "Bằng chứng hợp lệ và đáp ứng rubric.",
            },
            cookies=cookies,
        )
        assert reviewed.status_code == 200
        assert reviewed.json()["xp_awarded"] == 100
        assert reviewed.json()["track_completion_xp_awarded"] == (
            300 if day_number == 14 else 0
        )

    state = request(
        test_app,
        "GET",
        f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day",
    )
    assert state.status_code == 200
    assert state.json()["passed_days"] == 14
    assert state.json()["average_score"] == 90
    assert state.json()["completed"] is True
    assert state.json()["next_day_id"] is None

    repeated = request(
        test_app,
        "POST",
        f"/api/admin/practice-submissions/{last_submission_id}/review",
        json={
            "decision": "passed",
            "score": 92,
            "feedback": "Duyệt lại không tạo XP trùng.",
        },
        cookies=cookies,
    )
    assert repeated.status_code == 200
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["track_completion_xp_awarded"] == 0

    queue = request(
        test_app,
        "GET",
        "/api/admin/practice-submissions",
        cookies=cookies,
    )
    assert queue.status_code == 200
    assert len(queue.json()) == 14

    with database.session_factory() as session:
        stats = session.get(LearnerStats, learner_id)
        assert stats is not None
        assert stats.total_xp == 1700
        assert session.query(PracticeDayProgress).count() == 14


def test_practice_pages_work_without_javascript(
    test_app: FastAPI,
    database: Database,
) -> None:
    learner_id = create_learner(test_app, "Practice Page Learner")
    dashboard = request(test_app, "GET", f"/learners/{learner_id}/dashboard")
    assert dashboard.status_code == 200
    assert "14 chặng Camunda 7" in dashboard.text
    assert "Mở thẻ ngân hàng có OCR hỗ trợ" in dashboard.text

    overview = request(
        test_app, "GET", f"/learners/{learner_id}/practice/14-day"
    )
    assert overview.status_code == 200
    assert "0/14" in overview.text
    assert "Khởi động Camunda" in overview.text

    english_overview = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/practice/14-day?locale=en",
    )
    assert english_overview.status_code == 200
    assert '<html lang="en" data-locale="en">' in english_overview.text
    assert "14-Stage Camunda 7 Practice" in english_overview.text
    assert "Continue current stage" in english_overview.text

    day_page = request(
        test_app, "GET", f"/learners/{learner_id}/practice/14-day/day-01"
    )
    assert day_page.status_code == 200
    assert "Gửi mentor duyệt" in day_page.text

    english_day = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/practice/14-day/day-01?locale=en",
    )
    assert english_day.status_code == 200
    assert "Send for mentor review" in english_day.text
    assert "Vietnamese-first brief" in english_day.text
    assert "submit?locale=en" in english_day.text

    submitted = request(
        test_app,
        "POST",
        f"/learners/{learner_id}/practice/14-day/day-01/submit",
        data={
            "summary": "Tôi đã deploy process đầu tiên và kiểm tra instance kết thúc.",
            "evidence_label_1": "Commit",
            "evidence_url_1": "https://github.com/example/repo/commit/abc",
        },
        follow_redirects=False,
    )
    assert submitted.status_code == 303

    pending = request(
        test_app, "GET", f"/learners/{learner_id}/practice/14-day/day-01"
    )
    assert pending.status_code == 200
    assert "Đang chờ duyệt" in pending.text
    assert "Bài đã khóa chỉnh sửa" in pending.text

    cookies = admin_cookies(test_app, database)
    admin_page = request(
        test_app,
        "GET",
        "/admin/practice-submissions",
        cookies=cookies,
    )
    assert admin_page.status_code == 200
    assert "Practice Page Learner" in admin_page.text
    assert "Lưu review" in admin_page.text

    english_admin_page = request(
        test_app,
        "GET",
        "/admin/practice-submissions?locale=en",
        cookies=cookies,
    )
    assert english_admin_page.status_code == 200
    assert "Review the 14-stage practice track" in english_admin_page.text
    assert "Save review" in english_admin_page.text
