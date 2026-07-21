"""Additive migration coverage for historical certificate databases."""

from pathlib import Path
import sqlite3

from sqlalchemy import inspect, text

from app.core.database import Database
from app.domains.certificates.models import Certificate
from app.domains.certificates.service import _hash_payload


def test_legacy_certificate_gets_v1_policy_without_changing_hash_payload(
    tmp_path: Path,
) -> None:
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as connection:
        connection.execute(
            """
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
            )
            """
        )
        connection.execute(
            """
            INSERT INTO certificates VALUES (
                'legacy-id', 'CQA7-LEGACY', 'legacy-learner', 'Legacy Learner',
                'Camunda 7 Workflow Orchestration Foundations', '2026-07-01', 88,
                'Proficient', '["BPMN design"]', 'Smart Lab Purchase Approval',
                '2026-07-01 00:00:00', 'legacy-hash', 'valid', 'legacy.pdf'
            )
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
        certificate = session.get(Certificate, "legacy-id")
        assert certificate is not None
        assert b"assessment_policy_version" not in _hash_payload(certificate)
    database.dispose()
