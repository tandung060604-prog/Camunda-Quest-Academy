"""Persistent final-assessment attempts and issued local certificates."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.domains.profiles.models import utc_now


class FinalAssessmentAttempt(Base):
    __tablename__ = "final_assessment_attempts"
    __table_args__ = (
        UniqueConstraint(
            "learner_id", "attempt_number", name="uq_final_assessment_attempt"
        ),
        CheckConstraint(
            "attempt_number >= 1", name="ck_final_assessment_attempt_number"
        ),
        CheckConstraint(
            "score >= 0 AND score <= 100", name="ck_final_assessment_score"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answer_payload: Mapped[str] = mapped_column(Text, nullable=False)
    feedback_payload: Mapped[str] = mapped_column(Text, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class BossChallengeAttempt(Base):
    __tablename__ = "boss_challenge_attempts"
    __table_args__ = (
        UniqueConstraint(
            "learner_id", "challenge_id", "attempt_number", name="uq_boss_attempt"
        ),
        CheckConstraint("score >= 0 AND score <= 100", name="ck_boss_score"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"), nullable=False
    )
    challenge_id: Mapped[str] = mapped_column(String(80), nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answer_payload: Mapped[str] = mapped_column(Text, nullable=False)
    feedback_payload: Mapped[str] = mapped_column(Text, nullable=False)
    xp_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class Certificate(Base):
    __tablename__ = "certificates"
    __table_args__ = (
        CheckConstraint(
            "final_score >= 0 AND final_score <= 100", name="ck_certificate_score"
        ),
        CheckConstraint("status IN ('valid', 'revoked')", name="ck_certificate_status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    certificate_code: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False, index=True
    )
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    learner_name: Mapped[str] = mapped_column(String(80), nullable=False)
    course_name: Mapped[str] = mapped_column(String(160), nullable=False)
    completion_date: Mapped[date] = mapped_column(Date, nullable=False)
    final_score: Mapped[int] = mapped_column(Integer, nullable=False)
    classification: Mapped[str] = mapped_column(String(40), nullable=False)
    skills_json: Mapped[str] = mapped_column(Text, nullable=False)
    project_name: Mapped[str] = mapped_column(String(160), nullable=False)
    assessment_policy_version: Mapped[str] = mapped_column(
        String(40), nullable=False, default="v2-practice-2026-07-20"
    )
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verification_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="valid")
    pdf_path: Mapped[str] = mapped_column(String(255), nullable=False)
