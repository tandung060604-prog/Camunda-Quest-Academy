"""Transport schemas for learner profiles and dashboard data."""

from datetime import UTC, date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LearnerProfileCreate(BaseModel):
    display_name: str = Field(max_length=80)
    email: str | None = Field(default=None, max_length=254)
    avatar: str = Field(default="process-explorer", max_length=40)


class LearnerProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=254)
    avatar: str | None = Field(default=None, max_length=40)


class LearnerProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    display_name: str
    email: str | None
    avatar: str
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def attach_utc_to_sqlite_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


class LearnerStatsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    learner_id: str
    total_xp: int
    current_level: int
    streak_count: int
    last_meaningful_activity_date: date | None


class LearnerDashboardRead(BaseModel):
    profile: LearnerProfileRead
    stats: LearnerStatsRead
