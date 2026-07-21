"""Quiz scoring, staged feedback, lab validation, hints, and XP tests."""

import asyncio
from typing import Any

import httpx
from fastapi import FastAPI

from app.core.database import Database
from app.domains.profiles.models import LearnerStats


async def _request(
    application: FastAPI, method: str, path: str, **kwargs: Any
) -> httpx.Response:
    transport = httpx.ASGITransport(app=application)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as client:
        return await client.request(method, path, **kwargs)


def request(
    application: FastAPI, method: str, path: str, **kwargs: Any
) -> httpx.Response:
    return asyncio.run(_request(application, method, path, **kwargs))


def create_learner(application: FastAPI, name: str = "Assessment Learner") -> str:
    response = request(
        application, "POST", "/api/profiles", json={"display_name": name}
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def quiz_payload(learner_id: str, answer: str) -> dict[str, object]:
    correct_answers = {
        "question-00-01-01": "b",
        "question-00-01-02": "b",
        "question-00-01-03": "b",
        "question-00-01-04": "a",
        "question-00-01-05": "b",
        "question-00-01-06": "a",
        "question-00-01-07": "b",
        "question-00-01-08": "a",
        "question-00-01-09": "b",
        "question-00-01-10": "b",
    }
    selected_answers = (
        correct_answers
        if answer == "b"
        else {
            question_id: "a" if correct_answer == "b" else "b"
            for question_id, correct_answer in correct_answers.items()
        }
    )
    return {
        "learner_id": learner_id,
        "answers": selected_answers,
    }


def valid_orientation_submission() -> dict[str, object]:
    return {
        "classifications": {
            "token_animation": "simulation",
            "gateway_evaluation": "both",
            "tasklist_task_completion": "live_camunda_7",
            "cockpit_incident_inspection": "live_camunda_7",
            "local_quiz_scoring": "simulation",
            "rest_message_correlation": "live_camunda_7",
        },
        "academy_components": ["Python FastAPI", "local quiz scoring and simulation"],
        "external_components": ["Camunda 7 Process Engine", "Tasklist"],
        "disabled_message": "Live Mode disabled: no connection and no deployment occurred.",
    }


def _stats(database: Database, learner_id: str) -> LearnerStats:
    with database.session_factory() as session:
        stats = session.get(LearnerStats, learner_id)
        assert stats is not None
        session.expunge(stats)
        return stats


def test_quiz_feedback_progresses_and_xp_is_idempotent(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app)
    stages = ["misconception", "conceptual_hint", "similar_example", "full_solution"]

    for number, stage in enumerate(stages, start=1):
        response = request(
            test_app,
            "POST",
            "/api/quizzes/quiz-00-01/attempts",
            json=quiz_payload(learner_id, "a"),
        )
        assert response.status_code == 201
        result = response.json()
        assert result["attempt_number"] == number
        assert result["score"] == 0
        assert result["feedback"][0]["stage"] == stage
        assert result["feedback"][0]["correct_answer"] == ("b" if number == 4 else None)

    first_correct = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-00-01/attempts",
        json=quiz_payload(learner_id, "b"),
    )
    assert first_correct.status_code == 201
    assert first_correct.json()["score"] == 100
    assert first_correct.json()["passed"] is True
    assert first_correct.json()["xp_awarded"] == 140
    assert first_correct.json()["best_score"] == 100

    repeated = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-00-01/attempts",
        json=quiz_payload(learner_id, "b"),
    )
    assert repeated.status_code == 201
    assert repeated.json()["xp_awarded"] == 0
    assert _stats(database, learner_id).total_xp == 140

    history = request(
        test_app,
        "GET",
        f"/api/learners/{learner_id}/quizzes/quiz-00-01/attempts",
    )
    assert history.status_code == 200
    assert [item["attempt_number"] for item in history.json()] == list(range(1, 7))


def test_quiz_rejects_incomplete_answers(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app)
    response = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-00-01/attempts",
        json={"learner_id": learner_id, "answers": {"question-00-01-01": "b"}},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_assessment_submission"


def test_quiz_scoring_keeps_answer_ids_and_localizes_new_feedback(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Vietnamese Feedback Learner")
    response = request(
        test_app,
        "POST",
        "/api/quizzes/quiz-00-01/attempts?locale=vi",
        json=quiz_payload(learner_id, "a"),
    )
    assert response.status_code == 201
    assert response.json()["score"] == 0
    assert response.json()["feedback"][0]["question_id"] == "question-00-01-01"
    assert "không chứng minh" in response.json()["feedback"][0]["message"]


def test_lab_checks_and_hints_localize_without_changing_validation(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app, "Vietnamese Lab Learner")
    hint = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/hints?locale=vi",
        json={"learner_id": learner_id},
    )
    assert hint.status_code == 200
    assert "không phải engine deployment" in hint.json()["message"]

    result = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts?locale=vi",
        json={
            "learner_id": learner_id,
            "submission": valid_orientation_submission(),
        },
    )
    assert result.status_code == 201
    assert result.json()["passed"] is True
    assert result.json()["checks"][0]["message"].startswith("Cả sáu capability")


def test_lab_validation_hint_tracking_and_awards(
    test_app: FastAPI, database: Database
) -> None:
    learner_id = create_learner(test_app, "Hint Learner")
    hint = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/hints",
        json={"learner_id": learner_id},
    )
    assert hint.status_code == 200
    assert hint.json()["hint_number"] == 1
    assert hint.json()["bonus_available"] is False

    failed = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts",
        json={"learner_id": learner_id, "submission": {}},
    )
    assert failed.status_code == 201
    assert failed.json()["passed"] is False
    assert failed.json()["xp_awarded"] == 0

    passed = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts",
        json={"learner_id": learner_id, "submission": valid_orientation_submission()},
    )
    assert passed.status_code == 201
    assert passed.json()["passed"] is True
    assert passed.json()["hints_used"] == 1
    assert passed.json()["xp_awarded"] == 100

    repeated = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts",
        json={"learner_id": learner_id, "submission": valid_orientation_submission()},
    )
    assert repeated.json()["xp_awarded"] == 0
    assert _stats(database, learner_id).total_xp == 100

    history = request(
        test_app,
        "GET",
        f"/api/learners/{learner_id}/labs/lab-00-01/attempts",
    )
    assert history.status_code == 200
    assert [item["passed"] for item in history.json()] == [False, True, True]

    no_hint_learner = create_learner(test_app, "No Hint Learner")
    no_hint_pass = request(
        test_app,
        "POST",
        "/api/labs/lab-00-01/attempts",
        json={
            "learner_id": no_hint_learner,
            "submission": valid_orientation_submission(),
        },
    )
    assert no_hint_pass.json()["xp_awarded"] == 130
    assert _stats(database, no_hint_learner).total_xp == 130


def test_quiz_and_lab_pages_render_real_workflows(test_app: FastAPI) -> None:
    learner_id = create_learner(test_app, "Page Learner")
    quiz_page = request(test_app, "GET", f"/learners/{learner_id}/quizzes/quiz-00-01")
    assert quiz_page.status_code == 200
    assert "Quiz chấm bởi backend" in quiz_page.text
    assert "question-00-01-01" in quiz_page.text

    correct_answers = quiz_payload(learner_id, "b")["answers"]
    assert isinstance(correct_answers, dict)
    submitted = request(
        test_app,
        "POST",
        f"/learners/{learner_id}/quizzes/quiz-00-01/submit",
        data={
            f"answer__{question_id}": answer
            for question_id, answer in correct_answers.items()
        },
    )
    assert submitted.status_code == 200
    assert "100%" in submitted.text
    assert "140 XP" in submitted.text

    lab_page = request(test_app, "GET", f"/learners/{learner_id}/labs/lab-00-01")
    assert lab_page.status_code == 200
    assert "Nội dung JSON" in lab_page.text
    assert "Kiểm định lab" in lab_page.text

    english_quiz = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/quizzes/quiz-00-01?locale=en",
    )
    assert "Backend-scored quiz" in english_quiz.text

    english_lab = request(
        test_app,
        "GET",
        f"/learners/{learner_id}/labs/lab-00-01?locale=en",
    )
    assert "JSON submission" in english_lab.text
    assert "Validate lab" in english_lab.text
