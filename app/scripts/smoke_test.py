"""Start one Uvicorn process and verify the bootstrap endpoints."""

import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from http.cookiejar import CookieJar
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen

from app.domains.capstone.rubric import MILESTONES
from app.domains.assessments.validators import valid_structured_submission
from app.domains.certificates.catalog import QUESTIONS
from app.domains.curriculum.service import get_curriculum_service
from app.core.config import get_settings
from app.core.database import Database
from app.domains.auth.service import AuthService

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _available_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def _wait_for_health(url: str, process: subprocess.Popen[str]) -> None:
    deadline = time.monotonic() + 15
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            output = process.stdout.read() if process.stdout else ""
            raise RuntimeError(f"Uvicorn exited before startup:\n{output}")
        try:
            with urlopen(url, timeout=1) as response:  # noqa: S310
                payload = json.load(response)
            if payload == {"status": "ok", "mode": "simulation"}:
                return
            raise RuntimeError(f"Unexpected health payload: {payload!r}")
        except (OSError, URLError) as error:
            last_error = error
            time.sleep(0.1)
    raise TimeoutError(f"Health endpoint did not become ready: {last_error}")


def _stop_process(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        process.send_signal(getattr(signal, "CTRL_BREAK_EVENT"))
    else:
        process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _post_json(url: str, payload: dict[str, object]) -> dict[str, object]:
    request = Request(  # noqa: S310
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=3) as response:  # noqa: S310
        return dict(json.load(response))


def _post_empty(url: str) -> dict[str, object]:
    request = Request(url, data=b"", method="POST")  # noqa: S310
    with urlopen(request, timeout=3) as response:  # noqa: S310
        return dict(json.load(response))


def main() -> int:
    """Run the local process smoke test."""
    port = _available_port()
    command = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "--no-access-log",
    ]
    with TemporaryDirectory(prefix="camunda-quest-smoke-") as temporary_directory:
        temporary_path = Path(temporary_directory)
        environment = os.environ.copy()
        environment["CAMUNDA_QUEST_DATABASE_PATH"] = str(temporary_path / "smoke.db")
        environment["CAMUNDA_QUEST_CERTIFICATE_DIR"] = str(
            temporary_path / "certificates"
        )
        environment["CAMUNDA_QUEST_CERTIFICATE_SECRET"] = (
            "smoke-certificate-secret-123456789"
        )
        environment["CAMUNDA_QUEST_CERTIFICATE_BASE_URL"] = f"http://127.0.0.1:{port}"
        environment["CAMUNDA_QUEST_CAMUNDA_7_ENABLED"] = "false"
        creation_flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
        process = subprocess.Popen(  # noqa: S603
            command,
            cwd=PROJECT_ROOT,
            env=environment,
            creationflags=creation_flags,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            base_url = f"http://127.0.0.1:{port}"
            _wait_for_health(f"{base_url}/api/health", process)
            with urlopen(  # noqa: S310
                f"{base_url}/api/camunda/health",
                timeout=2,
            ) as response:
                camunda_health = json.load(response)
            if (
                camunda_health["status"] != "disabled"
                or camunda_health["connection_made"]
                or not camunda_health["simulation_available"]
            ):
                raise RuntimeError(
                    "Optional Camunda 7 adapter was not safely disabled by default"
                )
            with urlopen(f"{base_url}/", timeout=2) as response:  # noqa: S310
                page = response.read().decode("utf-8")
            if "Camunda Quest Academy" not in page:
                raise RuntimeError("Home page did not contain the application name")

            request = Request(  # noqa: S310
                f"{base_url}/api/profiles",
                data=json.dumps({"display_name": "Smoke Learner"}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(request, timeout=2) as response:  # noqa: S310
                profile = json.load(response)
            catalog = get_curriculum_service().catalog
            with urlopen(  # noqa: S310
                f"{base_url}/learners/{profile['id']}/dashboard",
                timeout=2,
            ) as response:
                dashboard = response.read().decode("utf-8")
            if "Smoke Learner" not in dashboard:
                raise RuntimeError(
                    "Learner dashboard did not render the created profile"
                )

            with urlopen(f"{base_url}/map", timeout=2) as response:  # noqa: S310
                learning_map = response.read().decode("utf-8")
            if "Học đồ tu luyện" not in learning_map:
                raise RuntimeError("Learning map did not render seeded modules")

            with urlopen(  # noqa: S310
                f"{base_url}/lessons/camunda-7-orientation",
                timeout=2,
            ) as response:
                lesson = response.read().decode("utf-8")
            if "Camunda 7 và điều phối quy trình" not in lesson:
                raise RuntimeError("Seeded lesson page did not render")

            with urlopen(  # noqa: S310
                f"{base_url}/lessons/camunda-7-orientation?locale=en",
                timeout=2,
            ) as response:
                english_lesson = response.read().decode("utf-8")
            if "Camunda 7 and Workflow Orchestration" not in english_lesson:
                raise RuntimeError("English lesson locale did not render")

            with urlopen(  # noqa: S310
                f"{base_url}/api/quizzes/quiz-00-01",
                timeout=2,
            ) as response:
                quiz = response.read().decode("utf-8")
            if "correct_answer" in quiz or "explanation" in quiz:
                raise RuntimeError("Public quiz payload exposed private answer fields")

            quiz_attempt_request = Request(  # noqa: S310
                f"{base_url}/api/quizzes/quiz-00-01/attempts",
                data=json.dumps(
                    {
                        "learner_id": profile["id"],
                        "answers": {
                            item.id: item.correct_answer
                            for item in catalog.quizzes["quiz-00-01"].questions
                        },
                    }
                ).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(quiz_attempt_request, timeout=2) as response:  # noqa: S310
                quiz_attempt = json.load(response)
            if quiz_attempt["score"] != 100 or quiz_attempt["xp_awarded"] != 140:
                raise RuntimeError("Backend quiz scoring or XP award was incorrect")

            with urlopen(  # noqa: S310
                f"{base_url}/learners/{profile['id']}/quizzes/quiz-00-01",
                timeout=2,
            ) as response:
                quiz_page = response.read().decode("utf-8")
            if "Lịch sử attempt" not in quiz_page:
                raise RuntimeError("Quiz page did not render attempt history")

            completion_request = Request(  # noqa: S310
                f"{base_url}/api/learners/{profile['id']}/lessons/lesson-00-01/complete",
                data=b"",
                method="POST",
            )
            with urlopen(completion_request, timeout=2) as response:  # noqa: S310
                completion = json.load(response)
            if completion["xp_awarded"] != 20:
                raise RuntimeError("Lesson completion did not award 20 XP")
            with urlopen(completion_request, timeout=2) as response:  # noqa: S310
                repeated_completion = json.load(response)
            if repeated_completion["xp_awarded"] != 0:
                raise RuntimeError("Repeated lesson completion duplicated XP")

            with urlopen(  # noqa: S310
                f"{base_url}/api/learners/{profile['id']}/gamification",
                timeout=2,
            ) as response:
                gamification = json.load(response)
            if gamification["total_xp"] != 160 or gamification["streak_count"] != 1:
                raise RuntimeError("Gamification totals or streak were incorrect")
            if not any(
                badge["slug"] == "first-process" and badge["unlocked"]
                for badge in gamification["badges"]
            ):
                raise RuntimeError("First Process badge was not unlocked")

            curriculum_submissions = (
                (
                    "lab-00-01",
                    {
                        "classifications": {
                            "token_animation": "simulation",
                            "gateway_evaluation": "both",
                            "tasklist_task_completion": "live_camunda_7",
                            "cockpit_incident_inspection": "live_camunda_7",
                            "local_quiz_scoring": "simulation",
                            "rest_message_correlation": "live_camunda_7",
                        },
                        "academy_components": [
                            "Python FastAPI",
                            "local quiz scoring and simulation",
                        ],
                        "external_components": [
                            "Camunda 7 Process Engine",
                            "Tasklist",
                        ],
                        "disabled_message": (
                            "Live Mode disabled: no connection and no deployment "
                            "occurred."
                        ),
                    },
                ),
                (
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
                        "exceptions": [
                            "rejection",
                            "vendor timeout",
                            "technical failure",
                        ],
                        "assumptions": ["threshold pending", "SLA pending"],
                        "measures": ["two-day approval", "zero lost requests"],
                    },
                ),
                (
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
                        "sequence_flows": [
                            {"id": f"flow_{index}"} for index in range(1, 5)
                        ],
                        "message_flows": [{"id": "message_vendor"}],
                    },
                ),
            )
            quiz_submissions = (
                (
                    "quiz-01-01",
                    {
                        item.id: item.correct_answer
                        for item in catalog.quizzes["quiz-01-01"].questions
                    },
                ),
                (
                    "quiz-02-01",
                    {
                        item.id: item.correct_answer
                        for item in catalog.quizzes["quiz-02-01"].questions
                    },
                ),
            )
            orientation_lab = _post_json(
                f"{base_url}/api/labs/{curriculum_submissions[0][0]}/attempts",
                {
                    "learner_id": profile["id"],
                    "submission": curriculum_submissions[0][1],
                },
            )
            if not orientation_lab["passed"]:
                raise RuntimeError("Orientation lab did not pass")
            for module_number in (1, 2):
                lesson_completion = _post_empty(
                    f"{base_url}/api/learners/{profile['id']}/lessons/"
                    f"lesson-0{module_number}-01/complete"
                )
                if lesson_completion["xp_awarded"] != 20:
                    raise RuntimeError(
                        f"Module {module_number} lesson did not complete"
                    )
                quiz_id, answers = quiz_submissions[module_number - 1]
                module_quiz = _post_json(
                    f"{base_url}/api/quizzes/{quiz_id}/attempts",
                    {"learner_id": profile["id"], "answers": answers},
                )
                if module_quiz["score"] != 100:
                    raise RuntimeError(f"Module {module_number} quiz did not pass")
                lab_id, submission = curriculum_submissions[module_number]
                module_lab = _post_json(
                    f"{base_url}/api/labs/{lab_id}/attempts",
                    {"learner_id": profile["id"], "submission": submission},
                )
                if not module_lab["passed"]:
                    raise RuntimeError(f"Module {module_number} lab did not pass")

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
                    completion = _post_empty(
                        f"{base_url}/api/learners/{profile['id']}/lessons/"
                        f"{lesson_id}/complete"
                    )
                    lesson_state = completion.get("lesson")
                    if (
                        not isinstance(lesson_state, dict)
                        or lesson_state.get("status") != "completed"
                    ):
                        raise RuntimeError(f"Lesson did not complete: {lesson_id}")
                for quiz_definition in catalog.quizzes.values():
                    if quiz_definition.lesson_id not in lesson_ids:
                        continue
                    result = _post_json(
                        f"{base_url}/api/quizzes/{quiz_definition.id}/attempts",
                        {
                            "learner_id": profile["id"],
                            "answers": {
                                item.id: item.correct_answer
                                for item in quiz_definition.questions
                            },
                        },
                    )
                    if result["score"] != 100:
                        raise RuntimeError(f"Quiz did not pass: {quiz_definition.id}")
                for lab_definition in catalog.labs.values():
                    if lab_definition.metadata.lesson_id not in lesson_ids:
                        continue
                    result = _post_json(
                        f"{base_url}/api/labs/{lab_definition.metadata.id}/attempts",
                        {
                            "learner_id": profile["id"],
                            "submission": valid_structured_submission(
                                lab_definition.metadata.validation_profile
                            ),
                        },
                    )
                    if not result["passed"]:
                        raise RuntimeError(
                            f"Lab did not pass: {lab_definition.metadata.id}"
                        )

            runtime_database = Database(temporary_path / "smoke.db")
            with runtime_database.session_factory() as session:
                AuthService(session, get_settings()).create_or_update_admin(
                    username="smoke.admin",
                    password="smokeadminpass123",
                    display_name="Smoke Mentor",
                )
            runtime_database.dispose()
            cookie_jar = CookieJar()
            admin_opener = build_opener(HTTPCookieProcessor(cookie_jar))
            login_request = Request(  # noqa: S310
                f"{base_url}/login",
                data=urlencode(
                    {
                        "username": "smoke.admin",
                        "password": "smokeadminpass123",
                        "next": "/admin/practice-submissions",
                    }
                ).encode(),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                method="POST",
            )
            with admin_opener.open(login_request, timeout=3) as response:  # noqa: S310
                if response.status != 200:
                    raise RuntimeError("Smoke mentor login did not complete")
            for day_number in range(1, 15):
                day_id = f"day-{day_number:02d}"
                practice_submission = _post_json(
                    f"{base_url}/api/learners/{profile['id']}/practice-tracks/"
                    f"camunda-7-14-day/days/{day_id}/submit",
                    {
                        "summary": (
                            f"Completed smoke practice stage {day_number} with "
                            "traceable evidence and review notes."
                        ),
                        "evidence_references": [
                            {
                                "label": "Smoke proof",
                                "url": "https://github.com/example/smoke-proof",
                            }
                        ],
                    },
                )
                review_request = Request(  # noqa: S310
                    f"{base_url}/api/admin/practice-submissions/"
                    f"{practice_submission['submission_id']}/review",
                    data=json.dumps(
                        {
                            "decision": "passed",
                            "score": 100,
                            "feedback": "Smoke evidence accepted.",
                        }
                    ).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with admin_opener.open(review_request, timeout=3) as response:  # noqa: S310
                    reviewed = json.load(response)
                if reviewed["xp_awarded"] != 100:
                    raise RuntimeError(f"Practice XP failed for {day_id}")
                expected_completion_xp = 300 if day_number == 14 else 0
                if reviewed["track_completion_xp_awarded"] != expected_completion_xp:
                    raise RuntimeError("Practice completion XP was incorrect")

            with urlopen(  # noqa: S310
                f"{base_url}/projects/ocr-bank-card-opening", timeout=2
            ) as response:
                project_page = response.read().decode("utf-8")
            if (
                "Mở thẻ ngân hàng có OCR hỗ trợ" not in project_page
                or "Repository: Chưa công bố" not in project_page
            ):
                raise RuntimeError("Content-only OCR showcase did not render")

            with urlopen(f"{base_url}/playground", timeout=2) as response:  # noqa: S310
                playground = response.read().decode("utf-8")
            if "Simulation Mode — không phải Camunda Process Engine" not in playground:
                raise RuntimeError("Playground did not show its simulation boundary")
            if "Live Camunda 7 REST" not in playground or "DISABLED" not in playground:
                raise RuntimeError(
                    "Playground did not show disabled Live Camunda status"
                )

            workflow_request = Request(  # noqa: S310
                f"{base_url}/api/simulation/workflow/run",
                data=json.dumps(
                    {
                        "request_id": "SMOKE-001",
                        "amount": 1500,
                        "manager_approved": True,
                        "finance_approved": True,
                        "vendor_outcome": "message_received",
                        "persistence_outcome": "success",
                    }
                ).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(workflow_request, timeout=2) as response:  # noqa: S310
                workflow = json.load(response)
            if (
                workflow["status"] != "approved"
                or workflow["engine_instance_id"] is not None
            ):
                raise RuntimeError(
                    "Workflow simulation returned an invalid local-only result"
                )

            for milestone in MILESTONES:
                capstone_request = Request(  # noqa: S310
                    f"{base_url}/api/learners/{profile['id']}/capstone/{milestone.id}/submit",
                    data=json.dumps({"submission": milestone.example}).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(capstone_request, timeout=2) as response:  # noqa: S310
                    capstone_milestone = json.load(response)
                if capstone_milestone["milestone"]["score"] != milestone.max_score:
                    raise RuntimeError(f"Capstone milestone failed: {milestone.id}")
            capstone_validation_request = Request(  # noqa: S310
                f"{base_url}/api/learners/{profile['id']}/capstone/validate",
                data=b"",
                method="POST",
            )
            with urlopen(capstone_validation_request, timeout=2) as response:  # noqa: S310
                capstone_validation = json.load(response)
            if (
                not capstone_validation["completed"]
                or capstone_validation["total_score"] != 100
                or capstone_validation["xp_awarded"] != 1000
            ):
                raise RuntimeError("Full capstone did not complete reproducibly")

            assessment = _post_json(
                f"{base_url}/api/learners/{profile['id']}/assessment/submit",
                {
                    "answers": {
                        question.id: question.correct_answer for question in QUESTIONS
                    }
                },
            )
            if assessment["score"] != 100 or not assessment["passed"]:
                raise RuntimeError("Final assessment did not pass")
            with urlopen(  # noqa: S310
                f"{base_url}/api/learners/{profile['id']}/assessment",
                timeout=3,
            ) as response:
                eligibility = json.load(response)
            if not eligibility["eligible"] or eligibility["final_score"] != 85:
                raise RuntimeError("Weighted certificate eligibility was incorrect")

            certificate = _post_empty(
                f"{base_url}/api/learners/{profile['id']}/certificates"
            )
            certificate_code = certificate["certificate_code"]
            with urlopen(  # noqa: S310
                f"{base_url}/api/certificates/{certificate_code}/verify",
                timeout=3,
            ) as response:
                verification = json.load(response)
            if verification["status"] != "valid" or (
                "not an official Camunda certification"
                not in verification["disclaimer"]
            ):
                raise RuntimeError("Certificate verification was not valid")
            with urlopen(  # noqa: S310
                f"{base_url}/api/certificates/{certificate_code}/pdf",
                timeout=3,
            ) as response:
                pdf_header = response.read(5)
            if pdf_header != b"%PDF-":
                raise RuntimeError("Certificate endpoint did not return a PDF")
        finally:
            _stop_process(process)

    print(
        "Smoke test passed: health, profile, dashboard, curriculum, safe quiz "
        "payload, scoring, idempotent XP, badge, streak, and attempt page responded "
        "plus a local-only workflow simulation and the full 100-point capstone "
        "followed by reviewed practice, the content-only OCR showcase, final "
        "assessment, weighted eligibility, PDF certificate, "
        "public verification, and a safely disabled optional Camunda 7 adapter "
        "from one Uvicorn process."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
