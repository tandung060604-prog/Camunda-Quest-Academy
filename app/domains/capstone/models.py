"""Current reproducible result for each learner capstone milestone."""

from datetime import datetime

from sqlalchemy import (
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


class CapstoneProgress(Base):
    __tablename__ = "capstone_progress"
    __table_args__ = (
        UniqueConstraint(
            "learner_id", "milestone", name="uq_capstone_learner_milestone"
        ),
        CheckConstraint(
            "status IN ('submitted', 'passed')", name="ck_capstone_progress_status"
        ),
        CheckConstraint(
            "score >= 0 AND score <= max_score", name="ck_capstone_progress_score"
        ),
        CheckConstraint("max_score > 0", name="ck_capstone_progress_max_score"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    learner_id: Mapped[str] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    milestone: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False)
    submission_payload: Mapped[str] = mapped_column(Text, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    passed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
