"""Content-only OCR project showcase tests."""

from pathlib import Path

from fastapi import FastAPI
import pytest

from app.core.config import PROJECT_ROOT
from app.domains.curriculum.errors import ContentValidationError
from app.domains.projects.content import load_project_showcase
from tests.test_assessments import create_learner, request


def test_project_showcase_is_local_content_without_fake_external_links(
    test_app: FastAPI,
) -> None:
    project = load_project_showcase(
        PROJECT_ROOT / "content" / "projects" / "ocr-bank-card-opening.yaml"
    )
    assert project.status == "design"
    assert len(project.test_matrix) == 10
    assert project.repository_url is None
    assert project.demo_url is None

    page = request(test_app, "GET", "/projects/ocr-bank-card-opening")
    assert page.status_code == 200
    assert "Mở thẻ ngân hàng có OCR hỗ trợ" in page.text
    assert "Repository: Chưa công bố" in page.text
    assert "Demo: Chưa công bố" in page.text
    assert "/static/images/ocr-bank-card-opening.webp" in page.text
    assert "không tuyên bố OCR đang chạy" in page.text
    assert 'type="file"' not in page.text
    assert 'target="_blank"' not in page.text

    learner_id = create_learner(test_app, "Project Showcase Learner")
    dashboard = request(test_app, "GET", f"/learners/{learner_id}/dashboard")
    assert dashboard.status_code == 200
    assert "Dự án mở rộng · Chưa nhúng runtime" in dashboard.text


def test_project_loader_rejects_non_https_external_link(tmp_path: Path) -> None:
    canonical = (
        PROJECT_ROOT / "content" / "projects" / "ocr-bank-card-opening.yaml"
    ).read_text(encoding="utf-8")
    invalid = tmp_path / "invalid-project.yaml"
    invalid.write_text(
        canonical.replace(
            "repository_url: null",
            "repository_url: http://localhost/repository",
        ),
        encoding="utf-8",
    )
    with pytest.raises(ContentValidationError, match="public HTTPS"):
        load_project_showcase(invalid)
