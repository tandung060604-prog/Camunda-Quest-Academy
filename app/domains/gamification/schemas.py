"""Public gamification, quest, and progression projections."""

from datetime import date, datetime

from pydantic import BaseModel


class LevelRead(BaseModel):
    number: int
    name: str
    minimum_xp: int
    next_level_xp: int | None
    xp_to_next_level: int | None
    realm_vi: str
    realm_en: str
    cultivation_title_vi: str
    progress_percent: int


class BadgeRead(BaseModel):
    slug: str
    title: str
    description: str
    icon: str
    unlocked: bool = False
    unlocked_at: datetime | None = None


class ArtifactRead(BaseModel):
    slug: str
    source_badge_slug: str
    name_vi: str
    name_en: str
    description_vi: str
    description_en: str
    symbol: str
    unlocked: bool


class CultivationRequirementRead(BaseModel):
    id: str
    kind: str
    label: str
    current: int
    target: int
    completed: bool
    action_url: str | None = None


class CultivationRead(BaseModel):
    realm_number: int
    realm_vi: str
    realm_en: str
    title_vi: str
    next_realm_vi: str | None
    next_realm_en: str | None
    progress_percent: int
    xp_ready: bool
    competency_ready: bool
    ready_for_breakthrough: bool
    requirements: list[CultivationRequirementRead]
    recommended_action: str
    recommended_url: str


class GamificationRead(BaseModel):
    learner_id: str
    total_xp: int
    level: LevelRead
    cultivation: CultivationRead
    streak_count: int
    last_meaningful_activity_date: date | None
    badges: list[BadgeRead]
    artifacts: list[ArtifactRead]
    sound_enabled: bool = False


class QuestRead(BaseModel):
    id: str
    title: str
    description: str
    current: int
    target: int
    completed: bool


class RegionTaskRead(BaseModel):
    id: str
    kind: str
    title: str
    completed: bool
    action_url: str


class LearnerModuleRead(BaseModel):
    id: str
    slug: str
    title: str
    order: int
    description: str
    total_xp: int
    locked: bool
    lock_reason: str | None
    lesson_count: int
    quiz_count: int
    lab_count: int
    first_lesson_slug: str | None
    completed_parts: int
    total_parts: int
    progress_percent: int
    completed: bool
    tasks: list[RegionTaskRead]
    next_action_url: str | None = None
    next_action_label: str | None = None


class LearningMapOverviewRead(BaseModel):
    learner_id: str
    modules: list[LearnerModuleRead]
    completed_regions: int
    total_regions: int
    journey_percent: int
    current_region: LearnerModuleRead | None


class LessonProgressRead(BaseModel):
    lesson_id: str
    status: str
    percent: int
    best_score: int | None
    completed_at: datetime | None


class LearnerProgressRead(BaseModel):
    learner_id: str
    modules: list[LearnerModuleRead]
    lessons: list[LessonProgressRead]


class LessonCompletionRead(BaseModel):
    lesson: LessonProgressRead
    xp_awarded: int
    total_xp: int
    level: LevelRead
    newly_unlocked_badges: list[BadgeRead]
