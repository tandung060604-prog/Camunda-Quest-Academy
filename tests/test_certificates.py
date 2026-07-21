"""Final assessment, weighted eligibility, PDF, and verification tests."""

from dataclasses import replace
import json
from pathlib import Path

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.database import Database
from app.domains.capstone.rubric import MILESTONES
from app.domains.assessments.validators import valid_structured_submission
from app.domains.certificates.catalog import BOSS_CHALLENGES, QUESTIONS
from app.domains.certificates.models import Certificate
from app.domains.curriculum.service import get_curriculum_service
from app.domains.practice.models import PracticeDayProgress
from app.domains.profiles.models import utc_now
from tests.test_assessments import (
    create_learner,
    request,
    valid_orientation_submission,
)

TEST_SECRET = "test-certificate-secret-123456789"


def _configure_certificate_dir(test_app: FastAPI, tmp_path: Path) -> Path:
    certificate_dir = tmp_path / "certificates"
    settings = replace(
        get_settings(),
        certificate_secret=TEST_SECRET,
        certificate_base_url="http://testserver",
        certificate_dir=certificate_dir,
    )
    test_app.dependency_overrides[get_settings] = lambda: settings
    return certificate_dir


def _quiz(
    test_app: FastAPI, learner_id: str, quiz_id: str, answers: dict[str, str]
) -> None:
    response = request(
        test_app,
        "POST",
        f"/api/quizzes/{quiz_id}/attempts",
        json={"learner_id": learner_id, "answers": answers},
    )
    assert response.status_code == 201
    assert response.json()["score"] == 100


def _lab(
    test_app: FastAPI, learner_id: str, lab_id: str, submission: dict[str, object]
) -> None:
    response = request(
        test_app,
        "POST",
        f"/api/labs/{lab_id}/attempts",
        json={"learner_id": learner_id, "submission": submission},
    )
    assert response.status_code == 201
    assert response.json()["passed"] is True


def _complete_seeded_curriculum(test_app: FastAPI, learner_id: str) -> None:
    catalog = get_curriculum_service().catalog
    request(
        test_app, "POST", f"/api/learners/{learner_id}/lessons/lesson-00-01/complete"
    )
    _quiz(
        test_app,
        learner_id,
        "quiz-00-01",
        {
            item.id: item.correct_answer
            for item in catalog.quizzes["quiz-00-01"].questions
        },
    )
    _lab(test_app, learner_id, "lab-00-01", valid_orientation_submission())

    request(
        test_app, "POST", f"/api/learners/{learner_id}/lessons/lesson-01-01/complete"
    )
    _quiz(
        test_app,
        learner_id,
        "quiz-01-01",
        {
            item.id: item.correct_answer
            for item in catalog.quizzes["quiz-01-01"].questions
        },
    )
    _lab(
        test_app,
        learner_id,
        "lab-01-01",
        {
            "trigger": "purchase request submitted",
            "outcomes": ["approved", "rejected", "timed out"],
            "actors": ["requester", "manager", "finance"],
            "systems": ["vendor portal"],
            "happy_path": [
                "submit",
                "manager approve",
                "finance approve",
                "vendor quote",
                "persist",
            ],
            "exceptions": ["rejection", "vendor timeout", "technical failure"],
            "assumptions": ["threshold pending", "SLA pending"],
            "measures": ["two-day approval", "zero lost requests"],
        },
    )

    request(
        test_app, "POST", f"/api/learners/{learner_id}/lessons/lesson-02-01/complete"
    )
    _quiz(
        test_app,
        learner_id,
        "quiz-02-01",
        {
            item.id: item.correct_answer
            for item in catalog.quizzes["quiz-02-01"].questions
        },
    )
    _lab(
        test_app,
        learner_id,
        "lab-02-01",
        {
            "process_definition_key": "smart-lab-purchase-approval",
            "participants": ["organization", "vendor"],
            "lanes": ["requester", "manager", "finance"],
            "flow_nodes": [
                {"id": "start_request"},
                {"id": "task_manager"},
                {"id": "gateway_decision"},
                {"id": "event_vendor"},
                {"id": "end_approved"},
            ],
            "sequence_flows": [{"id": f"flow_{index}"} for index in range(1, 5)],
            "message_flows": [{"id": "message_vendor"}],
        },
    )

    for module in sorted(catalog.modules.values(), key=lambda item: item.order):
        if module.order < 3:
            continue
        lesson_ids = [
            item.metadata.id
            for item in sorted(
                (
                    lesson
                    for lesson in catalog.lessons.values()
                    if lesson.metadata.module_id == module.id
                ),
                key=lambda item: item.metadata.order,
            )
        ]
        for lesson_id in lesson_ids:
            response = request(
                test_app,
                "POST",
                f"/api/learners/{learner_id}/lessons/{lesson_id}/complete",
            )
            assert response.status_code == 200
        for quiz in catalog.quizzes.values():
            if quiz.lesson_id in lesson_ids:
                _quiz(
                    test_app,
                    learner_id,
                    quiz.id,
                    {item.id: item.correct_answer for item in quiz.questions},
                )
        for lab in catalog.labs.values():
            if lab.metadata.lesson_id in lesson_ids:
                _lab(
                    test_app,
                    learner_id,
                    lab.metadata.id,
                    valid_structured_submission(lab.metadata.validation_profile),
                )


def _complete_practice(test_app: FastAPI, learner_id: str) -> None:
    database = test_app.state.database
    now = utc_now()
    with database.session_factory() as session:
        for day_number in range(1, 15):
            session.add(
                PracticeDayProgress(
                    learner_id=learner_id,
                    track_id="camunda-7-14-day",
                    day_id=f"day-{day_number:02d}",
                    status="passed",
                    score=100,
                    submission_payload=json.dumps(
                        {
                            "summary": "Completed practice evidence for eligibility.",
                            "evidence_references": [
                                {
                                    "label": "Proof",
                                    "url": "https://github.com/example/proof",
                                }
                            ],
                        }
                    ),
                    review_feedback="Passed by test mentor.",
                    submitted_at=now,
                    reviewed_at=now,
                    passed_at=now,
                    updated_at=now,
                )
            )
        session.commit()


def _complete_capstone(test_app: FastAPI, learner_id: str) -> None:
    for milestone in MILESTONES:
        response = request(
            test_app,
            "POST",
            f"/api/learners/{learner_id}/capstone/{milestone.id}/submit",
            json={"submission": milestone.example},
        )
        assert response.status_code == 200
    validation = request(
        test_app, "POST", f"/api/learners/{learner_id}/capstone/validate"
    )
    assert validation.json()["completed"] is True


def _pass_final_assessment(test_app: FastAPI, learner_id: str) -> None:
    response = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/assessment/submit",
        json={
            "answers": {question.id: question.correct_answer for question in QUESTIONS}
        },
    )
    assert response.status_code == 200
    assert response.json()["score"] == 100
    assert response.json()["passed"] is True


def _eligible_learner(test_app: FastAPI) -> str:
    learner_id = create_learner(test_app, "Nguyễn Lan Anh")
    _complete_seeded_curriculum(test_app, learner_id)
    _complete_practice(test_app, learner_id)
    _complete_capstone(test_app, learner_id)
    _pass_final_assessment(test_app, learner_id)
    return learner_id


def test_assessment_hides_answers_and_rejects_incomplete_submission(
    test_app: FastAPI,
) -> None:
    learner_id = create_learner(test_app)
    state = request(test_app, "GET", f"/api/learners/{learner_id}/assessment")
    assert state.status_code == 200
    assert len(state.json()["questions"]) == 10
    assert "correct_answer" not in state.text
    assert "explanation" not in state.text

    invalid = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/assessment/submit",
        json={"answers": {"final-01": "b"}},
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_final_assessment_submission"


def test_ineligible_certificate_is_rejected(test_app: FastAPI, tmp_path: Path) -> None:
    _configure_certificate_dir(test_app, tmp_path)
    learner_id = create_learner(test_app, "Not Eligible")
    response = request(test_app, "POST", f"/api/learners/{learner_id}/certificates")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "certificate_ineligible"
    assert "required-lessons" in response.json()["error"]["details"]["blockers"]


def test_boss_challenges_hide_answers_award_xp_once_and_raise_score(
    test_app: FastAPI,
) -> None:
    learner_id = _eligible_learner(test_app)
    public = request(test_app, "GET", f"/api/learners/{learner_id}/boss-challenges")
    assert public.status_code == 200
    assert len(public.json()["challenges"]) == 3
    assert "correct_answer" not in public.text
    assert "explanation" not in public.text

    for challenge_id, questions in BOSS_CHALLENGES.items():
        response = request(
            test_app,
            "POST",
            f"/api/learners/{learner_id}/boss-challenges/{challenge_id}/attempts",
            json={"answers": {item.id: item.correct_answer for item in questions}},
        )
        assert response.status_code == 200
        assert response.json()["score"] == 100
        assert response.json()["xp_awarded"] == 300
    repeated = request(
        test_app,
        "POST",
        f"/api/learners/{learner_id}/boss-challenges/boss-routing/attempts",
        json={
            "answers": {
                item.id: item.correct_answer for item in BOSS_CHALLENGES["boss-routing"]
            }
        },
    )
    assert repeated.json()["xp_awarded"] == 0
    eligibility = request(
        test_app, "GET", f"/api/learners/{learner_id}/assessment"
    ).json()
    assert eligibility["final_score"] == 100
    assert eligibility["classification"] == "Outstanding"


def test_weighted_eligibility_and_pdf_certificate_are_idempotent(
    test_app: FastAPI,
    database: Database,
    tmp_path: Path,
) -> None:
    certificate_dir = _configure_certificate_dir(test_app, tmp_path)
    learner_id = _eligible_learner(test_app)
    eligibility = request(
        test_app, "GET", f"/api/learners/{learner_id}/assessment"
    ).json()
    assert eligibility["eligible"] is True
    assert eligibility["final_score"] == 85
    assert eligibility["classification"] == "Proficient"
    assert (
        next(
            item
            for item in eligibility["components"]
            if item["id"] == "boss_challenges"
        )["raw_score"]
        == 0
    )

    issued = request(test_app, "POST", f"/api/learners/{learner_id}/certificates")
    assert issued.status_code == 200
    certificate = issued.json()
    assert certificate["learner_name"] == "Nguyễn Lan Anh"
    assert certificate["status"] == "valid"
    assert certificate["certificate_code"].startswith("CQA7-")

    repeated = request(test_app, "POST", f"/api/learners/{learner_id}/certificates")
    assert repeated.json()["certificate_code"] == certificate["certificate_code"]
    assert len(list(certificate_dir.glob("*.pdf"))) == 1

    pdf = request(
        test_app,
        "GET",
        f"/api/certificates/{certificate['certificate_code']}/pdf",
    )
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF-")
    assert len(pdf.content) > 10_000

    verification = request(
        test_app,
        "GET",
        f"/api/certificates/{certificate['certificate_code']}/verify",
    )
    assert verification.json()["status"] == "valid"
    assert "not an official Camunda certification" in verification.json()["disclaimer"]
    assert TEST_SECRET.encode() not in database.path.read_bytes()

    gamification = request(
        test_app, "GET", f"/api/learners/{learner_id}/gamification"
    ).json()
    graduate = next(
        item
        for item in gamification["badges"]
        if item["slug"] == "camunda-quest-graduate"
    )
    assert graduate["unlocked"] is True


def test_verification_reports_not_found_revoked_and_invalid(
    test_app: FastAPI,
    database: Database,
    tmp_path: Path,
) -> None:
    _configure_certificate_dir(test_app, tmp_path)
    missing = request(test_app, "GET", "/api/certificates/CQA7-NOT-REAL/verify")
    assert missing.status_code == 200
    assert missing.json()["status"] == "not_found"

    learner_id = _eligible_learner(test_app)
    issued = request(
        test_app, "POST", f"/api/learners/{learner_id}/certificates"
    ).json()
    code = issued["certificate_code"]
    with database.session_factory() as session:
        record = session.query(Certificate).filter_by(certificate_code=code).one()
        record.status = "revoked"
        session.commit()
    revoked = request(test_app, "GET", f"/api/certificates/{code}/verify")
    assert revoked.json()["status"] == "revoked"
    revoked_pdf = request(test_app, "GET", f"/api/certificates/{code}/pdf")
    assert revoked_pdf.status_code == 409

    with database.session_factory() as session:
        record = session.query(Certificate).filter_by(certificate_code=code).one()
        record.status = "valid"
        record.verification_hash = "0" * 64
        session.commit()
    invalid = request(test_app, "GET", f"/api/certificates/{code}/verify")
    assert invalid.json()["status"] == "invalid"


def test_verification_page_contains_required_disclaimer(
    test_app: FastAPI, tmp_path: Path
) -> None:
    _configure_certificate_dir(test_app, tmp_path)
    page = request(test_app, "GET", "/certificates/MISSING/verify")
    assert page.status_code == 200
    assert "NOT_FOUND" in page.text
    assert "not an official Camunda certification" in page.text
