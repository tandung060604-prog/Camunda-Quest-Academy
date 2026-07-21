"""Load and cross-validate local curriculum files."""

import json
from pathlib import Path
from typing import Any, TypeVar

import yaml
from pydantic import BaseModel, ValidationError
from yaml import YAMLError

from app.domains.curriculum.errors import ContentValidationError
from app.domains.curriculum.models import (
    ContentCatalog,
    CurriculumLocale,
    GlossaryTerm,
    LabDefinition,
    LabMetadata,
    LessonDefinition,
    LessonMetadata,
    LocalePackDefinition,
    LocalePackReference,
    LocalizedLabDefinition,
    LocalizedLessonDefinition,
    ManifestDefinition,
    ModuleDefinition,
    QuizDefinition,
)
from app.domains.curriculum.rendering import extract_headings, render_markdown

ModelType = TypeVar("ModelType", bound=BaseModel)
LESSON_HEADINGS = frozenset(
    {
        "Story",
        "Objectives",
        "Concept",
        "Everyday Example",
        "Camunda Example",
        "Knowledge Check",
        "Challenge",
        "Summary",
    }
)
LAB_HEADINGS = frozenset(
    {
        "Scenario",
        "Goal",
        "Starter state",
        "Steps",
        "Submission format",
        "Hints",
        "Completion criteria",
    }
)
VI_LESSON_HEADINGS = frozenset(
    {
        "Câu chuyện",
        "Mục tiêu",
        "Khái niệm",
        "Ví dụ đời thường",
        "Ví dụ Camunda",
        "Kiểm tra kiến thức",
        "Thử thách",
        "Tóm tắt",
    }
)
VI_LAB_HEADINGS = frozenset(
    {
        "Bối cảnh",
        "Mục tiêu",
        "Trạng thái ban đầu",
        "Các bước",
        "Định dạng nộp bài",
        "Gợi ý",
        "Tiêu chí hoàn thành",
    }
)


def _inside(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ContentValidationError([f"Path escapes content root: {relative}"])
    return candidate


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, YAMLError) as error:
        raise ContentValidationError([f"{path}: invalid YAML: {error}"]) from error
    if not isinstance(payload, dict):
        raise ContentValidationError([f"{path}: expected a YAML mapping"])
    return payload


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ContentValidationError([f"{path}: invalid JSON: {error}"]) from error


def _validate_model(
    model_type: type[ModelType],
    payload: Any,
    path: Path,
) -> ModelType:
    try:
        return model_type.model_validate(payload)
    except ValidationError as error:
        issues = [
            f"{path}: {'.'.join(str(part) for part in item['loc'])}: {item['msg']}"
            for item in error.errors()
        ]
        raise ContentValidationError(issues) from error


def _split_front_matter(path: Path) -> tuple[dict[str, Any], str]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise ContentValidationError(
            [f"{path}: could not read file: {error}"]
        ) from error
    if not lines or lines[0].strip() != "---":
        raise ContentValidationError([f"{path}: missing opening YAML front matter"])
    try:
        end_index = next(
            index
            for index, line in enumerate(lines[1:], start=1)
            if line.strip() == "---"
        )
    except StopIteration as error:
        raise ContentValidationError(
            [f"{path}: missing closing YAML front matter"]
        ) from error
    try:
        metadata = yaml.safe_load("\n".join(lines[1:end_index]))
    except YAMLError as error:
        raise ContentValidationError(
            [f"{path}: invalid front matter: {error}"]
        ) from error
    if not isinstance(metadata, dict):
        raise ContentValidationError([f"{path}: front matter must be a mapping"])
    return metadata, "\n".join(lines[end_index + 1 :]).strip()


def _unique_store(
    target: dict[str, Any],
    identifier: str,
    value: Any,
    resource: str,
) -> None:
    if identifier in target:
        raise ContentValidationError([f"Duplicate {resource} id: {identifier}"])
    target[identifier] = value


def _coverage_issue(
    resource: str,
    translated_ids: set[str],
    canonical_ids: set[str],
) -> str | None:
    missing = sorted(canonical_ids - translated_ids)
    extra = sorted(translated_ids - canonical_ids)
    details = []
    if missing:
        details.append("missing " + ", ".join(missing))
    if extra:
        details.append("unknown " + ", ".join(extra))
    return f"{resource}: " + "; ".join(details) if details else None


def _load_locale_pack(
    *,
    root: Path,
    locale: str,
    reference: LocalePackReference,
    modules: dict[str, ModuleDefinition],
    lessons: dict[str, LessonDefinition],
    quizzes: dict[str, QuizDefinition],
    labs: dict[str, LabDefinition],
    glossary: tuple[GlossaryTerm, ...],
) -> CurriculumLocale:
    path = _inside(root, reference.path)
    pack = _validate_model(LocalePackDefinition, _load_json(path), path)
    issues: list[str] = []
    if pack.locale != locale:
        issues.append(f"{path}: locale must be {locale}, got {pack.locale}")

    canonical_sets = {
        "modules": set(modules),
        "lessons": set(lessons),
        "quizzes": set(quizzes),
        "labs": set(labs),
        "glossary": {term.slug for term in glossary},
    }
    translated_sets = {
        "modules": set(pack.modules),
        "lessons": set(pack.lessons),
        "quizzes": set(pack.quizzes),
        "labs": set(pack.labs),
        "glossary": set(pack.glossary),
    }
    for resource, translated_ids in translated_sets.items():
        unknown = sorted(translated_ids - canonical_sets[resource])
        if unknown:
            issues.append(f"{path}: unknown {resource}: {', '.join(unknown)}")
        if reference.complete:
            coverage = _coverage_issue(
                f"{path}: complete {resource}",
                translated_ids,
                canonical_sets[resource],
            )
            if coverage:
                issues.append(coverage)

    lesson_heading_set = VI_LESSON_HEADINGS if locale == "vi" else LESSON_HEADINGS
    lab_heading_set = VI_LAB_HEADINGS if locale == "vi" else LAB_HEADINGS
    localized_lessons: dict[str, LocalizedLessonDefinition] = {}
    for lesson_id, localized in pack.lessons.items():
        headings = extract_headings(localized.markdown)
        missing_headings = lesson_heading_set - headings
        if missing_headings:
            issues.append(
                f"{path}: {lesson_id} missing localized headings "
                + ", ".join(sorted(missing_headings))
            )
        localized_lessons[lesson_id] = LocalizedLessonDefinition(
            title=localized.title,
            objectives=tuple(localized.objectives),
            content_html=render_markdown(localized.markdown),
            headings=headings,
        )

    localized_labs: dict[str, LocalizedLabDefinition] = {}
    for lab_id, localized_lab_content in pack.labs.items():
        headings = extract_headings(localized_lab_content.markdown)
        missing_headings = lab_heading_set - headings
        if missing_headings:
            issues.append(
                f"{path}: {lab_id} missing localized headings "
                + ", ".join(sorted(missing_headings))
            )
        localized_labs[lab_id] = LocalizedLabDefinition(
            title=localized_lab_content.title,
            content_html=render_markdown(localized_lab_content.markdown),
            headings=headings,
        )

    for quiz_id, localized_quiz in pack.quizzes.items():
        canonical_quiz = quizzes.get(quiz_id)
        if canonical_quiz is None:
            continue
        canonical_questions = {item.id: item for item in canonical_quiz.questions}
        translated_question_ids = set(localized_quiz.questions)
        if reference.complete:
            coverage = _coverage_issue(
                f"{path}: complete {quiz_id} questions",
                translated_question_ids,
                set(canonical_questions),
            )
            if coverage:
                issues.append(coverage)
        for question_id, localized_question in localized_quiz.questions.items():
            canonical_question = canonical_questions.get(question_id)
            if canonical_question is None:
                issues.append(f"{path}: {quiz_id} has unknown question {question_id}")
                continue
            canonical_options = {option.id for option in canonical_question.options}
            localized_options = set(localized_question.options)
            if localized_options != canonical_options:
                issues.append(
                    f"{path}: {question_id} option IDs must remain "
                    + ", ".join(sorted(canonical_options))
                )

    if issues:
        raise ContentValidationError(issues)
    return CurriculumLocale(
        locale=locale,
        complete=reference.complete,
        modules=pack.modules,
        lessons=localized_lessons,
        quizzes=pack.quizzes,
        labs=localized_labs,
        glossary=pack.glossary,
    )


def load_catalog(content_root: Path) -> ContentCatalog:
    """Load all configured content and fail on any invalid reference."""
    root = content_root.resolve()
    manifest_path = root / "manifest.yaml"
    manifest = _validate_model(
        ManifestDefinition,
        _load_yaml(manifest_path),
        manifest_path,
    )
    modules: dict[str, ModuleDefinition] = {}
    modules_by_slug: dict[str, ModuleDefinition] = {}
    lessons: dict[str, LessonDefinition] = {}
    lessons_by_slug: dict[str, LessonDefinition] = {}
    quizzes: dict[str, QuizDefinition] = {}
    labs: dict[str, LabDefinition] = {}

    for module_relative in manifest.modules:
        module_directory = _inside(root, module_relative)
        module_path = module_directory / "module.yaml"
        module = _validate_model(
            ModuleDefinition,
            _load_yaml(module_path),
            module_path,
        )
        _unique_store(modules, module.id, module, "module")
        _unique_store(modules_by_slug, module.slug, module, "module slug")

        for relative in module.lessons:
            path = _inside(module_directory, relative)
            metadata_payload, markdown = _split_front_matter(path)
            lesson_metadata = _validate_model(LessonMetadata, metadata_payload, path)
            if lesson_metadata.module_id != module.id:
                raise ContentValidationError(
                    [
                        f"{path}: module_id must be {module.id}, "
                        f"got {lesson_metadata.module_id}"
                    ]
                )
            lesson = LessonDefinition(
                metadata=lesson_metadata,
                markdown=markdown,
                content_html=render_markdown(markdown),
                headings=extract_headings(markdown),
            )
            _unique_store(lessons, lesson_metadata.id, lesson, "lesson")
            _unique_store(
                lessons_by_slug,
                lesson_metadata.slug,
                lesson,
                "lesson slug",
            )

        for relative in module.quizzes:
            path = _inside(module_directory, relative)
            quiz = _validate_model(QuizDefinition, _load_json(path), path)
            quiz_lesson = lessons.get(quiz.lesson_id)
            if quiz_lesson is None or quiz_lesson.metadata.module_id != module.id:
                raise ContentValidationError(
                    [f"{path}: lesson_id must reference a lesson in {module.id}"]
                )
            _unique_store(quizzes, quiz.id, quiz, "quiz")

        for relative in module.labs:
            path = _inside(module_directory, relative)
            metadata_payload, markdown = _split_front_matter(path)
            lab_metadata = _validate_model(LabMetadata, metadata_payload, path)
            lab_lesson = lessons.get(lab_metadata.lesson_id)
            if lab_lesson is None or lab_lesson.metadata.module_id != module.id:
                raise ContentValidationError(
                    [f"{path}: lesson_id must reference a lesson in {module.id}"]
                )
            lab = LabDefinition(
                metadata=lab_metadata,
                markdown=markdown,
                content_html=render_markdown(markdown),
                headings=extract_headings(markdown),
            )
            _unique_store(labs, lab_metadata.id, lab, "lab")

    glossary_path = _inside(root, manifest.glossary)
    glossary_payload = _load_json(glossary_path)
    if not isinstance(glossary_payload, list):
        raise ContentValidationError([f"{glossary_path}: expected a JSON array"])
    glossary = tuple(
        _validate_model(GlossaryTerm, item, glossary_path) for item in glossary_payload
    )
    locales = {
        locale: _load_locale_pack(
            root=root,
            locale=locale,
            reference=reference,
            modules=modules,
            lessons=lessons,
            quizzes=quizzes,
            labs=labs,
            glossary=glossary,
        )
        for locale, reference in manifest.locales.items()
    }
    catalog = ContentCatalog(
        modules=modules,
        modules_by_slug=modules_by_slug,
        lessons=lessons,
        lessons_by_slug=lessons_by_slug,
        quizzes=quizzes,
        labs=labs,
        glossary=glossary,
        locales=locales,
    )
    _validate_catalog(catalog)
    return catalog


def _validate_catalog(catalog: ContentCatalog) -> None:
    issues: list[str] = []
    module_orders: set[int] = set()
    glossary_slugs: set[str] = set()

    for module in catalog.modules.values():
        if module.order in module_orders:
            issues.append(f"Duplicate module order: {module.order}")
        module_orders.add(module.order)
        if module.unlock.type == "module_completed":
            if not module.unlock.module_id:
                issues.append(f"{module.id}: module_completed unlock needs module_id")
            elif module.unlock.module_id not in catalog.modules:
                issues.append(
                    f"{module.id}: unlock references unknown module {module.unlock.module_id}"
                )
        module_lessons = [
            lesson
            for lesson in catalog.lessons.values()
            if lesson.metadata.module_id == module.id
        ]
        expected_xp = sum(item.metadata.xp_reward for item in module_lessons) + sum(
            lab.metadata.xp_reward
            for lab in catalog.labs.values()
            if lab.metadata.lesson_id in {item.metadata.id for item in module_lessons}
        )
        if module.total_xp != expected_xp:
            issues.append(
                f"{module.id}: total_xp {module.total_xp} does not match {expected_xp}"
            )

    for lesson in catalog.lessons.values():
        metadata = lesson.metadata
        if metadata.module_id not in catalog.modules:
            issues.append(f"{metadata.id}: unknown module {metadata.module_id}")
        missing_headings = LESSON_HEADINGS - lesson.headings
        if missing_headings:
            issues.append(
                f"{metadata.id}: missing headings {', '.join(sorted(missing_headings))}"
            )
        for prerequisite in metadata.prerequisites:
            if prerequisite not in catalog.lessons:
                issues.append(f"{metadata.id}: unknown prerequisite {prerequisite}")

    _validate_prerequisite_graph(catalog, issues)

    question_ids: set[str] = set()
    for quiz in catalog.quizzes.values():
        if quiz.lesson_id not in catalog.lessons:
            issues.append(f"{quiz.id}: unknown lesson {quiz.lesson_id}")
        if len(quiz.questions) != 10:
            issues.append(
                f"{quiz.id}: expected exactly 10 questions, got {len(quiz.questions)}"
            )
        category_counts = {
            category: sum(question.category == category for question in quiz.questions)
            for category in ("foundation", "scenario", "debugging")
        }
        expected_categories = {"foundation": 3, "scenario": 5, "debugging": 2}
        if category_counts != expected_categories:
            issues.append(
                f"{quiz.id}: expected category mix {expected_categories}, "
                f"got {category_counts}"
            )
        for question in quiz.questions:
            if question.id in question_ids:
                issues.append(f"Duplicate quiz question id: {question.id}")
            question_ids.add(question.id)
            option_ids = [option.id for option in question.options]
            if len(option_ids) != len(set(option_ids)):
                issues.append(f"{question.id}: duplicate option ids")
            if question.correct_answer not in option_ids:
                issues.append(f"{question.id}: correct_answer is not an option id")

    if len(question_ids) != 120:
        issues.append(
            f"Quiz bank must contain exactly 120 questions, got {len(question_ids)}"
        )

    for lab in catalog.labs.values():
        if lab.metadata.lesson_id not in catalog.lessons:
            issues.append(f"{lab.metadata.id}: unknown lesson {lab.metadata.lesson_id}")
        missing_headings = LAB_HEADINGS - lab.headings
        if missing_headings:
            issues.append(
                f"{lab.metadata.id}: missing headings {', '.join(sorted(missing_headings))}"
            )

    for term in catalog.glossary:
        if term.slug in glossary_slugs:
            issues.append(f"Duplicate glossary slug: {term.slug}")
        glossary_slugs.add(term.slug)

    if issues:
        raise ContentValidationError(issues)


def _validate_prerequisite_graph(
    catalog: ContentCatalog,
    issues: list[str],
) -> None:
    states: dict[str, int] = {}

    def visit(lesson_id: str, path: tuple[str, ...]) -> None:
        state = states.get(lesson_id, 0)
        if state == 1:
            issues.append("Prerequisite cycle: " + " -> ".join((*path, lesson_id)))
            return
        if state == 2:
            return
        states[lesson_id] = 1
        lesson = catalog.lessons[lesson_id]
        for prerequisite in lesson.metadata.prerequisites:
            if prerequisite in catalog.lessons:
                visit(prerequisite, (*path, lesson_id))
        states[lesson_id] = 2

    for lesson_id in catalog.lessons:
        visit(lesson_id, ())
