"""Additive migration coverage for historical certificate databases."""

from pathlib import Path
import sqlite3

from sqlalchemy import inspect, text

from app.core.database import Database
from app.domains.assessments.models import LabAttempt, QuizAttempt, XpAward
from app.domains.certificates.models import Certificate
from app.domains.certificates.service import _hash_payload
from app.domains.profiles.models import LearnerProfile


def test_legacy_history_survives_additive_assessment_policy_migration(
    tmp_path: Path,
) -> None:
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as connection:
        connection.executescript(
            """
            CREATE TABLE learner_profiles (
                id VARCHAR(36) PRIMARY KEY,
                display_name VARCHAR(80) NOT NULL,
                email VARCHAR(254),
                avatar VARCHAR(40) NOT NULL,
                created_at DATETIME NOT NULL,
                updated_at DATETIME NOT NULL
            );
            CREATE TABLE quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id VARCHAR(36) NOT NULL,
                quiz_id VARCHAR(100) NOT NULL,
                attempt_number INTEGER NOT NULL,
                score INTEGER NOT NULL,
                passed BOOLEAN NOT NULL,
                answer_payload TEXT NOT NULL,
                feedback_payload TEXT NOT NULL,
                xp_awarded INTEGER NOT NULL,
                started_at DATETIME NOT NULL,
                completed_at DATETIME NOT NULL
            );
            CREATE TABLE lab_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id VARCHAR(36) NOT NULL,
                lab_id VARCHAR(100) NOT NULL,
                attempt_number INTEGER NOT NULL,
                submission_payload TEXT NOT NULL,
                validation_result TEXT NOT NULL,
                hints_used INTEGER NOT NULL,
                passed BOOLEAN NOT NULL,
                xp_awarded INTEGER NOT NULL,
                completed_at DATETIME NOT NULL
            );
            CREATE TABLE xp_awards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id VARCHAR(36) NOT NULL,
                source_type VARCHAR(40) NOT NULL,
                source_id VARCHAR(100) NOT NULL,
                award_key VARCHAR(100) NOT NULL,
                amount INTEGER NOT NULL,
                created_at DATETIME NOT NULL
            );
            CREATE TABLE certificates (
                id VARCHAR(36) PRIMARY KEY,
                certificate_code VARCHAR(40) NOT NULL UNIQUE,
                learner_id VARCHAR(36) NOT NULL,
                learner_name VARCHAR(80) NOT NULL,
                course_name VARCHAR(160) NOT NULL,
                completion_date DATE NOT NULL,
                final_score INTEGER NOT NULL,
                classification VARCHAR(40) NOT NULL,
                skills_json TEXT NOT NULL,
                project_name VARCHAR(160) NOT NULL,
                issued_at DATETIME NOT NULL,
                verification_hash VARCHAR(64) NOT NULL,
                status VARCHAR(20) NOT NULL,
                pdf_path VARCHAR(255) NOT NULL
            );

            INSERT INTO learner_profiles VALUES (
                'legacy-learner', 'Legacy Learner', 'legacy@example.com',
                'process-explorer', '2026-07-01 00:00:00',
                '2026-07-01 00:00:00'
            );
            INSERT INTO quiz_attempts VALUES (
                1, 'legacy-learner', 'quiz-00-01', 1, 90, 1,
                '{"question-00-01-01":"b"}', '{"status":"passed"}', 100,
                '2026-07-01 00:00:00', '2026-07-01 00:10:00'
            );
            INSERT INTO lab_attempts VALUES (
                1, 'legacy-learner', 'lab-00-01', 1, '{"mode":"simulation"}',
                '{"passed":true}', 1, 1, 60, '2026-07-01 00:20:00'
            );
            INSERT INTO xp_awards VALUES (
                1, 'legacy-learner', 'lab', 'lab-00-01', 'completion', 60,
                '2026-07-01 00:20:00'
            );
            INSERT INTO certificates VALUES (
                'legacy-id', 'CQA7-LEGACY', 'legacy-learner', 'Legacy Learner',
                'Camunda 7 Workflow Orchestration Foundations', '2026-07-01', 88,
                'Proficient', '["BPMN design"]', 'Smart Lab Purchase Approval',
                '2026-07-01 00:00:00', 'legacy-hash', 'valid', 'legacy.pdf'
            );
            """
        )

    database = Database(path)
    database.create_schema()
    columns = {item["name"] for item in inspect(database.engine).get_columns("certificates")}
    assert "assessment_policy_version" in columns
    with database.engine.connect() as connection:
        policy = connection.scalar(
            text(
                "SELECT assessment_policy_version FROM certificates "
                "WHERE id = 'legacy-id'"
            )
        )
    assert policy == "v1-legacy-lab"

    with database.session_factory() as session:
        profile = session.get(LearnerProfile, "legacy-learner")
        quiz = session.get(QuizAttempt, 1)
        lab = session.get(LabAttempt, 1)
        award = session.get(XpAward, 1)
        certificate = session.get(Certificate, "legacy-id")
        assert profile is not None
        assert profile.display_name == "Legacy Learner"
        assert quiz is not None
        assert (quiz.quiz_id, quiz.score, quiz.xp_awarded) == ("quiz-00-01", 90, 100)
        assert lab is not None
        assert (lab.lab_id, lab.passed, lab.xp_awarded) == ("lab-00-01", True, 60)
        assert award is not None
        assert (award.source_id, award.amount) == ("lab-00-01", 60)
        assert certificate is not None
        assert b"assessment_policy_version" not in _hash_payload(certificate)
    database.dispose()
