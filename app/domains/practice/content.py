"""Validated local content for the reviewed practice track."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from app.core.config import PROJECT_ROOT
from app.domains.curriculum.errors import ContentValidationError
from app.domains.curriculum.loader import (
    _inside,
    _load_yaml,
    _split_front_matter,
    _validate_model,
)
from app.domains.curriculum.rendering import extract_headings, render_markdown

PRACTICE_HEADINGS = frozenset({"Overview", "Tasks", "Evidence", "Review", "Summary"})
TRACK_ID = "camunda-7-14-day"


class PracticeContentModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PracticeTrackMetadata(PracticeContentModel):
    id: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=500)
    days: list[str] = Field(min_length=14, max_length=14)


class PracticeDayMetadata(PracticeContentModel):
    id: str = Field(pattern=r"^day-(?:0[1-9]|1[0-4])$")
    order: int = Field(ge=1, le=14)
    title: str = Field(min_length=1, max_length=160)
    objectives: list[str] = Field(min_length=1, max_length=6)
    prerequisite_day: str | None = None
    estimated_minutes: int = Field(gt=0, le=480)
    checklist: list[str] = Field(min_length=1, max_length=20)
    required_evidence: list[str] = Field(min_length=1, max_length=8)
    expected_artifacts: list[str] = Field(min_length=1, max_length=10)
    review_rubric: list[str] = Field(min_length=1, max_length=10)
    xp_reward: int = Field(ge=0, le=500)
    module_ids: list[str] = Field(default_factory=list, max_length=12)


@dataclass(frozen=True)
class PracticeDayDefinition:
    metadata: PracticeDayMetadata
    markdown: str
    content_html: str


@dataclass(frozen=True)
class PracticeTrackDefinition:
    metadata: PracticeTrackMetadata
    days: tuple[PracticeDayDefinition, ...]

    def day(self, day_id: str) -> PracticeDayDefinition | None:
        return next((item for item in self.days if item.metadata.id == day_id), None)


def load_practice_track(content_root: Path) -> PracticeTrackDefinition:
    root = content_root.resolve()
    track_path = root / "track.yaml"
    metadata = _validate_model(
        PracticeTrackMetadata,
        _load_yaml(track_path),
        track_path,
    )
    issues: list[str] = []
    if metadata.id != TRACK_ID:
        issues.append(f"{track_path}: id must be {TRACK_ID}")
    if len(set(metadata.days)) != 14:
        issues.append(f"{track_path}: day paths must be unique")

    days: list[PracticeDayDefinition] = []
    seen_ids: set[str] = set()
    for relative in metadata.days:
        path = _inside(root, relative)
        payload, markdown = _split_front_matter(path)
        day_metadata = _validate_model(PracticeDayMetadata, payload, path)
        if day_metadata.id in seen_ids:
            issues.append(f"{path}: duplicate practice day id {day_metadata.id}")
        seen_ids.add(day_metadata.id)
        missing_headings = PRACTICE_HEADINGS - extract_headings(markdown)
        if missing_headings:
            issues.append(
                f"{path}: missing headings {', '.join(sorted(missing_headings))}"
            )
        days.append(
            PracticeDayDefinition(
                metadata=day_metadata,
                markdown=markdown,
                content_html=render_markdown(markdown),
            )
        )

    ordered = sorted(days, key=lambda item: item.metadata.order)
    for index, definition in enumerate(ordered, start=1):
        expected_id = f"day-{index:02d}"
        expected_prerequisite = None if index == 1 else f"day-{index - 1:02d}"
        if definition.metadata.id != expected_id:
            issues.append(
                f"{definition.metadata.id}: order {index} must use id {expected_id}"
            )
        if definition.metadata.prerequisite_day != expected_prerequisite:
            issues.append(
                f"{definition.metadata.id}: prerequisite_day must be "
                f"{expected_prerequisite or 'null'}"
            )
        if definition.metadata.xp_reward != 100:
            issues.append(f"{definition.metadata.id}: xp_reward must be 100")
    if issues:
        raise ContentValidationError(issues)
    return PracticeTrackDefinition(metadata=metadata, days=tuple(ordered))


@lru_cache
def get_practice_track() -> PracticeTrackDefinition:
    return load_practice_track(PROJECT_ROOT / "content" / "practice")
