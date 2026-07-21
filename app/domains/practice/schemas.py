"""Transport models for practice content, submissions, and reviews."""

from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PracticeSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvidenceReference(PracticeSchema):
    label: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=9, max_length=500)

    @field_validator("label")
    @classmethod
    def label_not_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("label cannot be blank")
        return normalized

    @field_validator("url")
    @classmethod
    def https_reference_only(cls, value: str) -> str:
        normalized = value.strip()
        parsed = urlsplit(normalized)
        if (
            parsed.scheme != "https"
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError("evidence URL must be a public HTTPS reference")
        return normalized


class PracticeSubmissionCreate(PracticeSchema):
    summary: str = Field(min_length=20, max_length=2000)
    evidence_references: list[EvidenceReference] = Field(min_length=1, max_length=10)

    @field_validator("summary")
    @classmethod
    def summary_not_blank(cls, value: str) -> str:
        return value.strip()


class PracticeReviewCreate(PracticeSchema):
    decision: Literal["passed", "changes_requested"]
    score: int = Field(ge=0, le=100)
    feedback: str = Field(min_length=1, max_length=2000)

    @field_validator("feedback")
    @classmethod
    def feedback_not_blank(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def decision_matches_score(self) -> "PracticeReviewCreate":
        if self.decision == "passed" and self.score < 80:
            raise ValueError("a passed review requires a score of at least 80")
        if self.decision == "changes_requested" and self.score >= 80:
            raise ValueError("changes_requested requires a score below 80")
        return self


class PracticeDayRead(PracticeSchema):
    id: str
    order: int
    title: str
    objectives: list[str]
    prerequisite_day: str | None
    estimated_minutes: int
    checklist: list[str]
    required_evidence: list[str]
    expected_artifacts: list[str]
    review_rubric: list[str]
    xp_reward: int
    module_ids: list[str]
    content_html: str


class PracticeTrackRead(PracticeSchema):
    id: str
    title: str
    description: str
    days: list[PracticeDayRead]


class PracticeDayStateRead(PracticeDayRead):
    submission_id: int | None = None
    status: Literal["not_started", "submitted", "changes_requested", "passed"]
    score: int | None = None
    review_feedback: str | None = None
    available: bool
    evidence_references: list[EvidenceReference] = Field(default_factory=list)
    summary: str | None = None
    submitted_at: datetime | None = None
    reviewed_at: datetime | None = None
    passed_at: datetime | None = None


class PracticeTrackStateRead(PracticeSchema):
    learner_id: str
    track_id: str
    title: str
    description: str
    passed_days: int
    total_days: int
    progress_percent: int
    average_score: int
    completed: bool
    next_day_id: str | None
    days: list[PracticeDayStateRead]


class PracticeReviewResultRead(PracticeSchema):
    submission_id: int
    learner_id: str
    day_id: str
    status: str
    score: int
    feedback: str
    xp_awarded: int
    track_completion_xp_awarded: int
    reviewed_at: datetime


class PracticeSubmissionQueueItem(PracticeSchema):
    submission_id: int
    learner_id: str
    learner_name: str
    day_id: str
    day_title: str
    status: str
    score: int | None
    summary: str
    evidence_references: list[EvidenceReference]
    submitted_at: datetime
    review_feedback: str | None
