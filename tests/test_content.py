"""Curriculum loading, validation, and public-projection tests."""

import asyncio
import json
import shutil
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI

from app.core.config import PROJECT_ROOT
from app.domains.curriculum.errors import ContentValidationError
from app.domains.curriculum.loader import load_catalog


async def _get(application: FastAPI, path: str) -> httpx.Response:
    transport = httpx.ASGITransport(app=application)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        return await client.get(path)


def get(application: FastAPI, path: str) -> httpx.Response:
    return asyncio.run(_get(application, path))


def test_seed_catalog_is_complete_and_cross_referenced() -> None:
    catalog = load_catalog(PROJECT_ROOT / "content")

    assert len(catalog.modules) == 12
    assert len(catalog.lessons) == 45
    assert len(catalog.quizzes) == 12
    assert sum(len(item.questions) for item in catalog.quizzes.values()) == 120
    assert all(len(item.questions) == 10 for item in catalog.quizzes.values())
    assert all(
        {
            category: sum(
                question.category == category for question in quiz.questions
            )
            for category in ("foundation", "scenario", "debugging")
        }
        == {"foundation": 3, "scenario": 5, "debugging": 2}
        for quiz in catalog.quizzes.values()
    )
    assert len(catalog.labs) == 15
    assert len(catalog.glossary) == 15
    assert catalog.lessons["lesson-02-01"].metadata.prerequisites == ["lesson-01-01"]
    assert catalog.locales["vi"].complete is True
    assert len(catalog.locales["vi"].modules) == 12
    assert len(catalog.locales["vi"].lessons) == 45
    assert (
        sum(len(quiz.questions) for quiz in catalog.locales["vi"].quizzes.values())
        == 120
    )
    assert len(catalog.locales["vi"].labs) == 15


def test_module_map_and_lesson_page_render(test_app: FastAPI) -> None:
    modules = get(test_app, "/api/modules")
    assert modules.status_code == 200
    assert len(modules.json()) == 12
    assert modules.json()[0]["locked"] is False
    assert all(item["locked"] for item in modules.json()[1:])

    learning_map = get(test_app, "/map")
    assert learning_map.status_code == 200
    assert "12 học vực Camunda 7" in learning_map.text
    assert "Tiến vào học vực" in learning_map.text

    lesson = get(test_app, "/lessons/camunda-7-orientation")
    assert lesson.status_code == 200
    assert "Camunda 7 và điều phối quy trình" in lesson.text
    assert "Simulation Mode" in lesson.text
    assert "data-lesson-scroll" in lesson.text
    assert "data-lesson-toc" in lesson.text
    assert "data-reading-progress" in lesson.text
    assert "Mục lục thư quyển" in lesson.text

    english_lesson = get(test_app, "/lessons/camunda-7-orientation?locale=en")
    assert english_lesson.status_code == 200
    assert "Camunda 7 and Workflow Orchestration" in english_lesson.text
    assert "Scroll contents" in english_lesson.text


def test_vietnamese_curriculum_api_preserves_private_quiz_boundary(
    test_app: FastAPI,
) -> None:
    lesson = get(test_app, "/api/lessons/camunda-7-orientation?locale=vi")
    assert lesson.status_code == 200
    assert lesson.json()["title"] == "Camunda 7 và điều phối quy trình"
    assert "đài kiểm soát không lưu" in lesson.json()["content_html"]

    quiz = get(test_app, "/api/quizzes/quiz-00-01?locale=vi")
    assert quiz.status_code == 200
    assert quiz.json()["title"] == "Kiểm tra định hướng Camunda 7"
    assert quiz.json()["questions"][0]["prompt"].startswith("Phát biểu nào")
    assert "correct_answer" not in quiz.text
    assert "explanation" not in quiz.text

    lab = get(test_app, "/api/labs/lab-00-01?locale=vi")
    assert lab.status_code == 200
    assert lab.json()["title"] == "Phân loại ranh giới vận hành Camunda 7"
    assert "validation_profile" not in lab.text


def test_public_quiz_and_lab_hide_private_fields(test_app: FastAPI) -> None:
    quiz = get(test_app, "/api/quizzes/quiz-00-01")
    assert quiz.status_code == 200
    assert len(quiz.json()["questions"]) == 10
    assert quiz.json()["questions"][0]["category"] == "foundation"
    assert quiz.json()["questions"][-1]["category"] == "debugging"
    assert "correct_answer" not in quiz.text
    assert "explanation" not in quiz.text

    lab = get(test_app, "/api/labs/lab-00-01")
    assert lab.status_code == 200
    assert "validation_profile" not in lab.text
    assert "orientation-boundary-v1" not in lab.text


def test_invalid_content_reference_fails_clearly(tmp_path: Path) -> None:
    copied_content = tmp_path / "content"
    shutil.copytree(PROJECT_ROOT / "content", copied_content)
    lesson_path = (
        copied_content
        / "modules"
        / "module-02-bpmn-foundation"
        / "lessons"
        / "lesson-02-01.md"
    )
    lesson_path.write_text(
        lesson_path.read_text(encoding="utf-8").replace(
            "module_id: module-02",
            "module_id: missing-module",
        ),
        encoding="utf-8",
    )

    with pytest.raises(ContentValidationError, match="module_id must be module-02"):
        load_catalog(copied_content)


def test_quiz_category_mix_is_enforced(tmp_path: Path) -> None:
    copied_content = tmp_path / "content"
    shutil.copytree(PROJECT_ROOT / "content", copied_content)
    quiz_path = (
        copied_content
        / "modules"
        / "module-00-orientation"
        / "quizzes"
        / "quiz-00-01.json"
    )
    quiz_path.write_text(
        quiz_path.read_text(encoding="utf-8").replace(
            '"category": "foundation"',
            '"category": "scenario"',
            1,
        ),
        encoding="utf-8",
    )

    with pytest.raises(ContentValidationError, match="expected category mix"):
        load_catalog(copied_content)


def test_locale_pack_cannot_change_stable_quiz_option_ids(tmp_path: Path) -> None:
    copied_content = tmp_path / "content"
    shutil.copytree(PROJECT_ROOT / "content", copied_content)
    locale_path = copied_content / "locales" / "vi.json"
    locale_path.write_text(
        locale_path.read_text(encoding="utf-8").replace(
            '"c": "Chỉ hoạt động khi Tasklist đang chạy."',
            '"changed": "Chỉ hoạt động khi Tasklist đang chạy."',
        ),
        encoding="utf-8",
    )

    with pytest.raises(ContentValidationError, match="option IDs must remain"):
        load_catalog(copied_content)


def test_complete_locale_pack_cannot_omit_canonical_content(tmp_path: Path) -> None:
    copied_content = tmp_path / "content"
    shutil.copytree(PROJECT_ROOT / "content", copied_content)
    locale_path = copied_content / "locales" / "vi.json"
    locale_data = json.loads(locale_path.read_text(encoding="utf-8"))
    del locale_data["lessons"]["lesson-11-04"]
    locale_path.write_text(
        json.dumps(locale_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(ContentValidationError, match="complete lessons: missing"):
        load_catalog(copied_content)


def test_curriculum_not_found_uses_stable_error(test_app: FastAPI) -> None:
    response = get(test_app, "/api/lessons/not-real")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "curriculum_not_found"
