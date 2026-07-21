"""Private validated content definitions."""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContentModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ManifestDefinition(ContentModel):
    version: int = 1
    modules: list[str] = Field(min_length=1)
    glossary: str
    locales: dict[str, "LocalePackReference"] = Field(default_factory=dict)


class LocalePackReference(ContentModel):
    path: str
    complete: bool = False


class UnlockRule(ContentModel):
    type: Literal["always", "module_completed"]
    module_id: str | None = None


class ModuleDefinition(ContentModel):
    id: str
    slug: str
    title: str
    order: int = Field(ge=0)
    description: str
    unlock: UnlockRule
    total_xp: int = Field(ge=0)
    lessons: list[str] = Field(min_length=1)
    quizzes: list[str] = Field(min_length=1)
    labs: list[str] = Field(min_length=1)


class LessonMetadata(ContentModel):
    id: str
    module_id: str
    slug: str
    title: str
    order: int = Field(ge=1)
    estimated_minutes: int = Field(gt=0, le=180)
    objectives: list[str] = Field(min_length=1)
    prerequisites: list[str]
    xp_reward: int = Field(ge=0)
    required: bool


class QuizOption(ContentModel):
    id: str
    text: str


class QuizFeedbackDefinition(ContentModel):
    misconception: str
    conceptual_hint: str
    similar_example: str


class QuizQuestionDefinition(ContentModel):
    id: str
    type: Literal["single_choice"]
    category: Literal["foundation", "scenario", "debugging"]
    prompt: str
    options: list[QuizOption] = Field(min_length=2)
    correct_answer: str
    explanation: str
    feedback: QuizFeedbackDefinition
    difficulty: Literal["easy", "medium", "hard"]


class QuizDefinition(ContentModel):
    id: str
    lesson_id: str
    title: str
    passing_score: int = Field(ge=0, le=100)
    questions: list[QuizQuestionDefinition] = Field(min_length=1)


class LabMetadata(ContentModel):
    id: str
    lesson_id: str
    title: str
    estimated_minutes: int = Field(gt=0, le=240)
    xp_reward: int = Field(ge=0)
    required: bool
    validation_profile: str


class GlossaryTerm(ContentModel):
    slug: str
    term: str
    definition: str


class LocalizedModuleContent(ContentModel):
    title: str
    description: str


class LocalizedLessonContent(ContentModel):
    title: str
    objectives: list[str] = Field(min_length=1)
    markdown: str


class LocalizedQuizFeedback(ContentModel):
    misconception: str
    conceptual_hint: str
    similar_example: str


class LocalizedQuizQuestion(ContentModel):
    prompt: str
    options: dict[str, str] = Field(min_length=2)
    explanation: str
    feedback: LocalizedQuizFeedback


class LocalizedQuizContent(ContentModel):
    title: str
    questions: dict[str, LocalizedQuizQuestion] = Field(min_length=1)


class LocalizedLabContent(ContentModel):
    title: str
    markdown: str


class LocalizedGlossaryContent(ContentModel):
    term: str
    definition: str


class LocalePackDefinition(ContentModel):
    version: int = 1
    locale: str = Field(pattern=r"^[a-z]{2}(?:-[A-Z]{2})?$")
    modules: dict[str, LocalizedModuleContent] = Field(default_factory=dict)
    lessons: dict[str, LocalizedLessonContent] = Field(default_factory=dict)
    quizzes: dict[str, LocalizedQuizContent] = Field(default_factory=dict)
    labs: dict[str, LocalizedLabContent] = Field(default_factory=dict)
    glossary: dict[str, LocalizedGlossaryContent] = Field(default_factory=dict)


@dataclass(frozen=True)
class LessonDefinition:
    metadata: LessonMetadata
    markdown: str
    content_html: str
    headings: frozenset[str]


@dataclass(frozen=True)
class LabDefinition:
    metadata: LabMetadata
    markdown: str
    content_html: str
    headings: frozenset[str]


@dataclass(frozen=True)
class LocalizedLessonDefinition:
    title: str
    objectives: tuple[str, ...]
    content_html: str
    headings: frozenset[str]


@dataclass(frozen=True)
class LocalizedLabDefinition:
    title: str
    content_html: str
    headings: frozenset[str]


@dataclass(frozen=True)
class CurriculumLocale:
    locale: str
    complete: bool
    modules: dict[str, LocalizedModuleContent]
    lessons: dict[str, LocalizedLessonDefinition]
    quizzes: dict[str, LocalizedQuizContent]
    labs: dict[str, LocalizedLabDefinition]
    glossary: dict[str, LocalizedGlossaryContent]


@dataclass(frozen=True)
class ContentCatalog:
    modules: dict[str, ModuleDefinition]
    modules_by_slug: dict[str, ModuleDefinition]
    lessons: dict[str, LessonDefinition]
    lessons_by_slug: dict[str, LessonDefinition]
    quizzes: dict[str, QuizDefinition]
    labs: dict[str, LabDefinition]
    glossary: tuple[GlossaryTerm, ...]
    locales: dict[str, CurriculumLocale]
