"""Strict local loader for non-executable project showcases."""

from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import PROJECT_ROOT
from app.domains.curriculum.loader import _load_yaml, _validate_model


class ProjectContentModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class WorkflowStep(ProjectContentModel):
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1, max_length=120)
    owner: str = Field(min_length=1, max_length=80)
    description: str = Field(min_length=1, max_length=500)
    output: str = Field(min_length=1, max_length=200)


class ArchitectureBoundary(ProjectContentModel):
    component: str = Field(min_length=1, max_length=120)
    responsibility: str = Field(min_length=1, max_length=500)
    location: Literal["academy", "external_project"]


class ProjectMilestone(ProjectContentModel):
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1, max_length=120)
    status: Literal["planned", "in_progress", "ready_for_review", "accepted"]
    acceptance: str = Field(min_length=1, max_length=500)


class ProjectTestCase(ProjectContentModel):
    id: str = Field(pattern=r"^[0-9]{3}$")
    condition: str = Field(min_length=1, max_length=200)
    expected_outcome: Literal["Auto Continue", "Manual Review", "Request Reupload"]


class ProjectShowcase(ProjectContentModel):
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1, max_length=160)
    status: Literal["concept", "design", "implementation", "validation", "complete"]
    summary: str = Field(min_length=1, max_length=800)
    problem: str = Field(min_length=1, max_length=1200)
    business_value: list[str] = Field(min_length=1, max_length=8)
    workflow_steps: list[WorkflowStep] = Field(min_length=3, max_length=10)
    architecture_boundary: list[ArchitectureBoundary] = Field(
        min_length=2, max_length=10
    )
    scope: list[str] = Field(min_length=1, max_length=12)
    out_of_scope: list[str] = Field(min_length=1, max_length=12)
    milestones: list[ProjectMilestone] = Field(min_length=1, max_length=10)
    acceptance_criteria: list[str] = Field(min_length=1, max_length=15)
    test_matrix: list[ProjectTestCase] = Field(min_length=10, max_length=20)
    deliverables: list[str] = Field(min_length=1, max_length=12)
    repository_url: str | None = Field(default=None, max_length=500)
    demo_url: str | None = Field(default=None, max_length=500)

    @field_validator("repository_url", "demo_url")
    @classmethod
    def optional_https_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        normalized = value.strip()
        parsed = urlsplit(normalized)
        if (
            parsed.scheme != "https"
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError("external project links must use public HTTPS URLs")
        return normalized


def load_project_showcase(path: Path) -> ProjectShowcase:
    project = _validate_model(ProjectShowcase, _load_yaml(path.resolve()), path)
    if project.id != "ocr-bank-card-opening":
        from app.domains.curriculum.errors import ContentValidationError

        raise ContentValidationError(
            [f"{path}: project id must be ocr-bank-card-opening"]
        )
    if len({item.id for item in project.test_matrix}) != len(project.test_matrix):
        from app.domains.curriculum.errors import ContentValidationError

        raise ContentValidationError([f"{path}: test case IDs must be unique"])
    return project


@lru_cache
def get_ocr_project_showcase() -> ProjectShowcase:
    return load_project_showcase(
        PROJECT_ROOT / "content" / "projects" / "ocr-bank-card-opening.yaml"
    )
