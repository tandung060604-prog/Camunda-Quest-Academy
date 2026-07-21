"""Read-only administrator statistics and leaderboard schemas."""

from datetime import datetime

from pydantic import BaseModel


class AdminSummaryRead(BaseModel):
    total_profiles: int
    total_accounts: int
    admin_accounts: int
    total_xp: int
    average_xp: int
    completed_lessons: int
    mastered_regions: int
    quiz_attempts: int
    quiz_pass_rate: int
    lab_attempts: int
    lab_pass_rate: int
    practice_submitted: int
    practice_changes_requested: int
    practice_passed: int
    practice_average_score: int
    certificates_issued: int


class LeaderboardEntryRead(BaseModel):
    rank: int
    learner_id: str
    username: str | None
    display_name: str
    role: str
    total_xp: int
    level_number: int
    level_name: str
    completed_lessons: int
    mastered_regions: int
    quiz_attempts: int
    quizzes_passed: int
    lab_attempts: int
    labs_passed: int
    last_activity_at: datetime | None


class RecentActivityRead(BaseModel):
    learner_id: str
    display_name: str
    username: str | None
    event_type: str
    created_at: datetime


class AdminDashboardRead(BaseModel):
    summary: AdminSummaryRead
    leaderboard: list[LeaderboardEntryRead]
    recent_activity: list[RecentActivityRead]
