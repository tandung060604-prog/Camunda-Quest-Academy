"""Final assessment, eligibility, certificate, and verification schemas."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class FinalOptionRead(BaseModel):
    id: str
    text: str


class FinalQuestionRead(BaseModel):
    id: str
    prompt: str
    options: list[FinalOptionRead]


class FinalAssessmentSubmission(BaseModel):
    answers: dict[str, str] = Field(min_length=1)


class BossChallengeRead(BaseModel):
    id: str
    title: str
    questions: list[FinalQuestionRead]
    best_score: int
    passed: bool


class BossChallengeListRead(BaseModel):
    learner_id: str
    challenges: list[BossChallengeRead]


class FinalFeedbackRead(BaseModel):
    question_id: str
    correct: bool
    correct_answer: str
    explanation: str


class BossChallengeAttemptRead(BaseModel):
    challenge_id: str
    attempt_number: int
    score: int
    passed: bool
    feedback: list[FinalFeedbackRead]
    xp_awarded: int
    best_score: int


class FinalAssessmentAttemptRead(BaseModel):
    attempt_id: int
    attempt_number: int
    score: int
    passed: bool
    feedback: list[FinalFeedbackRead]
    best_score: int


class FinalAttemptSummaryRead(BaseModel):
    attempt_number: int
    score: int
    passed: bool
    completed_at: datetime


class AssessmentComponentRead(BaseModel):
    id: str
    label: str
    raw_score: int
    weight: int
    weighted_points: int


class EligibilityRequirementRead(BaseModel):
    id: str
    label: str
    passed: bool
    actual: str
    required: str


class EligibilityRead(BaseModel):
    learner_id: str
    questions: list[FinalQuestionRead]
    attempts: list[FinalAttemptSummaryRead]
    components: list[AssessmentComponentRead]
    requirements: list[EligibilityRequirementRead]
    final_score: int
    classification: str | None
    eligible: bool
    blockers: list[str]


class CertificateRead(BaseModel):
    certificate_code: str
    learner_id: str
    learner_name: str
    course_name: str
    completion_date: date
    final_score: int
    classification: str
    skills: list[str]
    project_name: str
    assessment_policy_version: str
    issued_at: datetime
    status: Literal["valid", "revoked"]
    verification_url: str


class CertificateVerificationRead(BaseModel):
    certificate_code: str
    status: Literal["valid", "revoked", "invalid", "not_found"]
    learner_name: str | None = None
    course_name: str | None = None
    completion_date: date | None = None
    final_score: int | None = None
    classification: str | None = None
    project_name: str | None = None
    assessment_policy_version: str | None = None
    issued_at: datetime | None = None
    disclaimer: str
