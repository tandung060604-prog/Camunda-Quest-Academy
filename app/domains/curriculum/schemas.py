"""Public curriculum response models that exclude private answers and rules."""

from pydantic import BaseModel


class ModuleSummary(BaseModel):
    id: str
    slug: str
    title: str
    order: int
    description: str
    total_xp: int
    locked: bool
    lock_reason: str | None
    lesson_count: int
    first_lesson_slug: str | None


class LessonSummary(BaseModel):
    id: str
    slug: str
    title: str
    order: int
    estimated_minutes: int
    xp_reward: int
    required: bool


class ModuleDetail(ModuleSummary):
    lessons: list[LessonSummary]


class LessonRead(BaseModel):
    id: str
    module_id: str
    slug: str
    title: str
    order: int
    estimated_minutes: int
    objectives: list[str]
    prerequisites: list[str]
    xp_reward: int
    required: bool
    content_html: str
    quiz_id: str | None
    lab_id: str | None


class QuizOptionRead(BaseModel):
    id: str
    text: str


class QuizQuestionRead(BaseModel):
    id: str
    type: str
    category: str
    prompt: str
    options: list[QuizOptionRead]
    difficulty: str


class QuizRead(BaseModel):
    id: str
    lesson_id: str
    title: str
    passing_score: int
    questions: list[QuizQuestionRead]


class LabRead(BaseModel):
    id: str
    lesson_id: str
    title: str
    estimated_minutes: int
    xp_reward: int
    required: bool
    content_html: str
