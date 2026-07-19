"""Eight-milestone capstone scoring, gates, XP, badge, and UI tests."""

from copy import deepcopy

from fastapi import FastAPI
from sqlalchemy import func, select

from app.core.database import Database
from app.domains.capstone.models import CapstoneProgress
from app.domains.capstone.rubric import MILESTONES
from app.domains.profiles.models import ActivityEvent, LearnerStats
from tests.test_assessments import create_learner, request


def _submit_example(test_app: FastAPI, learner_id: str, milestone_id: str):
    definition = next(item for item in MILESTONES if item.id == milestone_id)
    return request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/capstone/{milestone_id}/submit",
        json={"submission": definition.example},
    )


def test_capstone_catalog_and_schema_error(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app)
    state = request(test_app, "GET", f"/api/learners/{learner_id}/capstone")
    assert state.status_code == 200
    assert state.json()["project_name"] == "Smart Lab Purchase Approval"
    assert len(state.json()["milestones"]) == 8
    assert sum(item["max_score"] for item in state.json()["milestones"]) == 100
    assert state.json()["completed"] is False

    invalid = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/capstone/01-discovery/submit",
        json={"submission": {"trigger": "too little"}},
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_capstone_submission"
    assert invalid.json()["error"]["details"]["milestone"] == "01-discovery"


def test_same_capstone_payload_is_reproducible_and_upserted(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "Reproducible Capstone")
    first = _submit_example(test_app, learner_id, "01-discovery")
    repeated = _submit_example(test_app, learner_id, "01-discovery")
    assert first.status_code == 200
    assert first.json()["milestone"]["score"] == 10
    assert first.json()["milestone"]["status"] == "passed"
    assert repeated.json()["milestone"]["checks"] == first.json()["milestone"]["checks"]

    with database.session_factory() as session:
        rows = session.scalar(
            select(func.count(CapstoneProgress.id)).where(
                CapstoneProgress.learner_id == learner_id,
                CapstoneProgress.milestone == "01-discovery",
            )
        )
        events = session.scalar(
            select(func.count(ActivityEvent.id)).where(
                ActivityEvent.learner_id == learner_id,
                ActivityEvent.event_type == "capstone_milestone_completed",
            )
        )
    assert rows == 1
    assert events == 1


def test_mandatory_check_blocks_completion_even_above_80(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app, "Blocked Capstone")
    for definition in MILESTONES[1:]:
        response = _submit_example(test_app, learner_id, definition.id)
        assert response.status_code == 200
        assert response.json()["milestone"]["status"] == "passed"

    discovery = deepcopy(MILESTONES[0].example)
    discovery["outcomes"] = ["approved", "rejected", "cancelled"]
    blocked_submission = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/capstone/01-discovery/submit",
        json={"submission": discovery},
    )
    assert blocked_submission.status_code == 200
    assert blocked_submission.json()["total_score"] >= 80
    assert blocked_submission.json()["milestone"]["status"] == "submitted"

    validation = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/capstone/validate",
    )
    assert validation.json()["completed"] is False
    assert validation.json()["xp_awarded"] == 0
    assert "01-discovery:three-outcomes" in validation.json()["blocked_checks"]


def test_full_capstone_awards_xp_and_badge_once(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "Capstone Finisher")
    for definition in MILESTONES:
        response = _submit_example(test_app, learner_id, definition.id)
        assert response.status_code == 200
        assert response.json()["milestone"]["score"] == definition.max_score

    first_validation = request(
        test_app, "POST", f"/api/learners/{learner_id}/capstone/validate"
    )
    assert first_validation.status_code == 200
    assert first_validation.json()["total_score"] == 100
    assert first_validation.json()["mandatory_complete"] is True
    assert first_validation.json()["completed"] is True
    assert first_validation.json()["xp_awarded"] == 1000

    repeated = request(
        test_app, "POST", f"/api/learners/{learner_id}/capstone/validate"
    )
    assert repeated.json()["xp_awarded"] == 0
    with database.session_factory() as session:
        stats = session.get(LearnerStats, learner_id)
        assert stats is not None
        assert stats.total_xp == 1000
        assert stats.current_level == 5

    gamification = request(
        test_app, "GET", f"/api/learners/{learner_id}/gamification"
    ).json()
    final_badge = next(
        item
        for item in gamification["badges"]
        if item["slug"] == "final-project-finisher"
    )
    assert final_badge["unlocked"] is True


def test_capstone_workspace_renders_all_milestones(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app, "Capstone Page")
    page = request(test_app, "GET", f"/learners/{learner_id}/capstone")
    assert page.status_code == 200
    assert "Smart Lab Purchase Approval" in page.text
    assert page.text.count('class="milestone-card"') == 8
    assert "Validate toàn bộ capstone" in page.text
