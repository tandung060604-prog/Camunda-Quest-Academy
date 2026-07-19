"""Persistent quiz, lab, hint, and idempotent XP records."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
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


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 100", name="ck_quiz_attempts_score"),
        CheckConstraint("attempt_number >= 1", name="ck_quiz_attempts_number"),
        CheckConstraint("xp_awarded >= 0", name="ck_quiz_attempts_xp"),
        UniqueConstraint(
            "learner_id", "quiz_id", "attempt_number", name="uq_quiz_attempt_number"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    quiz_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    answer_payload: Mapped[str] = mapped_column(Text, nullable=False)
    feedback_payload: Mapped[str] = mapped_column(Text, nullable=False)
    xp_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class LabAttempt(Base):
    __tablename__ = "lab_attempts"
    __table_args__ = (
        CheckConstraint("attempt_number >= 1", name="ck_lab_attempts_number"),
        CheckConstraint("hints_used >= 0", name="ck_lab_attempts_hints"),
        CheckConstraint("xp_awarded >= 0", name="ck_lab_attempts_xp"),
        UniqueConstraint(
            "learner_id", "lab_id", "attempt_number", name="uq_lab_attempt_number"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lab_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    submission_payload: Mapped[str] = mapped_column(Text, nullable=False)
    validation_result: Mapped[str] = mapped_column(Text, nullable=False)
    hints_used: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    xp_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class LabHintUsage(Base):
    __tablename__ = "lab_hint_usage"
    __table_args__ = (
        CheckConstraint(
            "hint_number >= 1 AND hint_number <= 4", name="ck_lab_hint_number"
        ),
        UniqueConstraint(
            "learner_id", "lab_id", "hint_number", name="uq_lab_hint_usage"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lab_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    hint_number: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )


class XpAward(Base):
    __tablename__ = "xp_awards"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_xp_awards_amount"),
        UniqueConstraint(
            "learner_id",
            "source_type",
            "source_id",
            "award_key",
            name="uq_xp_award_source",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_type: Mapped[str] = mapped_column(String(40), nullable=False)
    source_id: Mapped[str] = mapped_column(String(100), nullable=False)
    award_key: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
