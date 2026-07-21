"""Levels, badges, quests, streaks, progress, and unlock tests."""

from datetime import date

from fastapi import FastAPI
from sqlalchemy import select

from app.core.database import Database
from app.domains.curriculum.service import get_curriculum_service
from app.domains.gamification.config import level_for_xp
from app.domains.gamification.service import GamificationService
from app.domains.profiles.models import Badge, LearnerBadge, LearnerStats
from tests.test_assessments import (
    create_learner,
    quiz_payload,
    request,
    valid_orientation_submission,
)


def test_level_threshold_boundaries() -> None:
    assert level_for_xp(0).number == 1
    assert level_for_xp(119).number == 1
    assert level_for_xp(120).number == 2
    assert level_for_xp(299).number == 2
    assert level_for_xp(300).number == 3
    assert level_for_xp(599).number == 3
    assert level_for_xp(600).number == 4
    assert level_for_xp(1000).number == 5
    assert level_for_xp(1600).number == 6


def test_badge_catalog_and_locked_content(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app)
    badges = request(test_app, "GET", "/api/badges")
    assert badges.status_code == 200
    assert len(badges.json()) == 12
    assert badges.json()[0]["unlocked"] is False

    locked = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-01-01/attempts",
        json={
            "learner_id": learner_id,
            "answers": {
                "question-01-01-01": "b",
                "question-01-01-02": "b",
                "question-01-01-03": "c",
            },
        },
    )
    assert locked.status_code == 409
    assert locked.json()["error"]["code"] == "content_locked"


def test_completion_updates_level_badge_quests_and_unlocks(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Progress Learner")
    completed = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/lessons/lesson-00-01/complete",
    )
    assert completed.status_code == 200
    assert completed.json()["xp_awarded"] == 20
    assert completed.json()["newly_unlocked_badges"][0]["slug"] == "first-process"

    quiz = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-00-01/attempts",
        json=quiz_payload(learner_id, "b"),
    )
    assert quiz.json()["xp_awarded"] == 140
    lab = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts",
        json={"learner_id": learner_id, "submission": valid_orientation_submission()},
    )
    assert lab.json()["xp_awarded"] == 130
    practice = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/day-01/submit",
        json={
            "summary": "Completed the first Camunda practice stage with traceable proof.",
            "evidence_references": [
                {"label": "Proof", "url": "https://github.com/example/proof"}
            ],
        },
    )
    assert practice.status_code == 201

    gamification = request(test_app, "GET", f"/api/learners/{learner_id}/gamification")
    assert gamification.status_code == 200
    state = gamification.json()
    assert state["total_xp"] == 290
    assert state["level"]["number"] == 2
    assert state["level"]["name"] == "BPMN Apprentice"
    assert state["level"]["realm_vi"] == "Luyện Khí"
    assert state["level"]["realm_en"] == "Qi Refining"
    assert state["level"]["progress_percent"] == 94
    assert state["cultivation"]["realm_number"] == 1
    assert state["cultivation"]["realm_vi"] == "Khai Mạch"
    assert state["cultivation"]["xp_ready"] is True
    assert state["cultivation"]["competency_ready"] is True
    assert state["cultivation"]["ready_for_breakthrough"] is True
    assert state["streak_count"] == 1
    assert state["sound_enabled"] is False
    assert len(state["artifacts"]) == 6
    assert all(not artifact["unlocked"] for artifact in state["artifacts"])
    assert (
        next(item for item in state["badges"] if item["slug"] == "first-process")[
            "unlocked"
        ]
        is True
    )

    quests = request(test_app, "GET", f"/api/learners/{learner_id}/quests")
    assert quests.status_code == 200
    assert len(quests.json()) == 5
    assert all(item["completed"] for item in quests.json())

    progress = request(test_app, "GET", f"/api/learners/{learner_id}/progress")
    module_states = progress.json()["modules"]
    assert module_states[0]["completed"] is True
    assert module_states[0]["progress_percent"] == 100
    assert module_states[0]["completed_parts"] == module_states[0]["total_parts"]
    assert [task["kind"] for task in module_states[0]["tasks"]] == [
        "lesson",
        "quiz",
    ]
    assert module_states[0]["next_action_label"].startswith("Open the next region")
    assert module_states[1]["locked"] is False
    assert module_states[2]["locked"] is True

    repeat_lesson = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/lessons/lesson-00-01/complete",
    )
    assert repeat_lesson.json()["xp_awarded"] == 0
    refreshed = request(test_app, "GET", f"/api/learners/{learner_id}/gamification")
    assert refreshed.json()["total_xp"] == 290

    breakthrough = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/cultivation/breakthrough?locale=vi",
    )
    assert breakthrough.status_code == 200
    assert breakthrough.json()["realm_number"] == 2
    assert breakthrough.json()["realm_vi"] == "Luyện Khí"
    assert breakthrough.json()["ready_for_breakthrough"] is False


def test_xp_alone_cannot_unlock_cultivation_realm(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "XP Only Learner")
    with database.session_factory() as session:
        stats = session.get(LearnerStats, learner_id)
        assert stats is not None
        stats.total_xp = 1600
        stats.current_level = 6
        session.commit()

    gamification = request(
        test_app,
        "GET",
        f"/api/learners/{learner_id}/gamification?locale=vi",
    ).json()
    assert gamification["level"]["number"] == 6
    assert gamification["cultivation"]["realm_number"] == 1
    assert gamification["cultivation"]["xp_ready"] is True
    assert gamification["cultivation"]["competency_ready"] is False
    assert gamification["cultivation"]["ready_for_breakthrough"] is False
    assert gamification["cultivation"]["requirements"][1]["id"] == "module-00"

    blocked = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/cultivation/breakthrough",
    )
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "cultivation_gate_not_ready"


def test_scholarly_artifacts_derive_from_backend_badges(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "Artifact Learner")
    with database.session_factory() as session:
        badge = session.scalar(select(Badge).where(Badge.slug == "bpmn-explorer"))
        assert badge is not None
        session.add(LearnerBadge(learner_id=learner_id, badge_id=badge.id))
        session.commit()

    state = request(
        test_app,
        "GET",
        f"/api/learners/{learner_id}/gamification?locale=vi",
    ).json()
    brush = next(item for item in state["artifacts"] if item["slug"] == "bpmn-brush")
    compass = next(
        item for item in state["artifacts"] if item["slug"] == "gateway-compass"
    )
    assert brush["unlocked"] is True
    assert brush["source_badge_slug"] == "bpmn-explorer"
    assert brush["name_vi"] == "Bút BPMN"
    assert compass["unlocked"] is False


def test_streak_is_same_day_idempotent_and_resets_without_penalty(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "Streak Learner")
    with database.session_factory() as session:
        service = GamificationService(session, get_curriculum_service())
        service.record_meaningful_action(learner_id, date(2026, 7, 10))
        service.record_meaningful_action(learner_id, date(2026, 7, 10))
        assert session.get(LearnerStats, learner_id).streak_count == 1  # type: ignore[union-attr]
        service.record_meaningful_action(learner_id, date(2026, 7, 11))
        assert session.get(LearnerStats, learner_id).streak_count == 2  # type: ignore[union-attr]
        service.record_meaningful_action(learner_id, date(2026, 7, 14))
        stats = session.get(LearnerStats, learner_id)
        assert stats is not None
        assert stats.streak_count == 1
        assert stats.last_meaningful_activity_date == date(2026, 7, 14)


def test_dashboard_map_and_completion_feedback_are_accessible(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Web Progress Learner")
    dashboard = request(test_app, "GET", f"/learners/{learner_id}/dashboard")
    assert dashboard.status_code == 200
    assert "Process Explorer" in dashboard.text
    assert "Công khóa hằng ngày" in dashboard.text
    assert "Âm thanh tắt mặc định" in dashboard.text
    assert 'data-cultivation-realm="Khai Mạch"' in dashboard.text
    assert "Pháp khí học thuật" in dashboard.text
    assert dashboard.text.count('class="artifact-item') == 6
    assert "không có vật phẩm ngẫu nhiên" in dashboard.text

    learning_map = request(test_app, "GET", f"/map?learner_id={learner_id}")
    assert learning_map.status_code == 200
    assert 'role="progressbar"' in learning_map.text
    assert "Mười hai đạo vực Camunda 7" in learning_map.text
    assert "Cửa ải kế tiếp" in learning_map.text
    assert "Tinh thông học vực" in learning_map.text
    assert 'data-map-journey-progress="0"' in learning_map.text
    assert 'class="adventure-atlas"' in learning_map.text
    assert "Đạo giới Camunda 7" in learning_map.text
    assert "Bạn đang ở đây" in learning_map.text
    assert "data-map-locate" in learning_map.text
    assert learning_map.text.count("data-region-id=") == 12

    locked_lesson = request(
        test_app,
        "GET",
        f"/lessons/discover-as-is-to-be?learner_id={learner_id}",
    )
    assert locked_lesson.status_code == 409

    completion = request(
        test_app,
        "POST",
        f"/learners/{learner_id}/lessons/lesson-00-01/complete",
    )
    assert completion.status_code == 200
    assert 'role="status"' in completion.text
    assert "+20 XP" in completion.text
    assert "First Process" in completion.text
