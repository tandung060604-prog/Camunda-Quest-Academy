"""SQLAlchemy persistence operations for learner profiles."""

from sqlalchemy.orm import Session

from app.domains.profiles.models import (
    ActivityEvent,
    LearnerProfile,
    LearnerStats,
)


class ProfileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add_profile(self, profile: LearnerProfile) -> None:
        self.session.add(profile)

    def add_stats(self, stats: LearnerStats) -> None:
        self.session.add(stats)

    def add_activity(self, activity: ActivityEvent) -> None:
        self.session.add(activity)

    def get_profile(self, learner_id: str) -> LearnerProfile | None:
        return self.session.get(LearnerProfile, learner_id)

    def get_stats(self, learner_id: str) -> LearnerStats | None:
        return self.session.get(LearnerStats, learner_id)
