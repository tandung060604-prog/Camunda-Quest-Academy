"""Persistence queries for current capstone milestone results."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.assessments.models import XpAward
from app.domains.capstone.models import CapstoneProgress
from app.domains.profiles.models import LearnerProfile, LearnerStats


class CapstoneRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def learner(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)

    def milestone(self, learner_id: str, milestone: str) -> CapstoneProgress | None:
        return self.session.scalar(
            select(CapstoneProgress).where(
                CapstoneProgress.learner_id == learner_id,
                CapstoneProgress.milestone == milestone,
            )
        )

    def milestones(self, learner_id: str) -> list[CapstoneProgress]:
        return list(
            self.session.scalars(
                select(CapstoneProgress).where(
                    CapstoneProgress.learner_id == learner_id
                )
            )
        )

    def award_exists(self, learner_id: str, source_id: str, award_key: str) -> bool:
        return (
            self.session.scalar(
                select(XpAward.id).where(
                    XpAward.learner_id == learner_id,
                    XpAward.source_type == "capstone",
                    XpAward.source_id == source_id,
                    XpAward.award_key == award_key,
                )
            )
            is not None
        )
