"""Validate every configured curriculum file and reference."""

import sys

from app.core.config import PROJECT_ROOT
from app.domains.assessments.validators import validation_profile_ids
from app.domains.curriculum.errors import ContentValidationError
from app.domains.curriculum.loader import load_catalog
from app.domains.curriculum.service import CurriculumService
from app.domains.practice.content import load_practice_track
from app.domains.projects.content import load_project_showcase


def main() -> int:
    try:
        catalog = load_catalog(PROJECT_ROOT / "content")
    except ContentValidationError as error:
        print(str(error), file=sys.stderr)
        return 1
    unknown_profiles = sorted(
        {
            lab.metadata.validation_profile
            for lab in catalog.labs.values()
            if lab.metadata.validation_profile not in validation_profile_ids()
        }
    )
    practice_track = load_practice_track(PROJECT_ROOT / "content" / "practice")
    project_showcase = load_project_showcase(
        PROJECT_ROOT / "content" / "projects" / "ocr-bank-card-opening.yaml"
    )
    unknown_practice_modules = sorted(
        {
            module_id
            for day in practice_track.days
            for module_id in day.metadata.module_ids
            if module_id not in catalog.modules
        }
    )
    question_count = sum(len(quiz.questions) for quiz in catalog.quizzes.values())
    completion_issues = []
    if len(catalog.lessons) < 45:
        completion_issues.append("at least 45 lessons are required")
    if question_count != 120:
        completion_issues.append("exactly 120 quiz questions are required")
    if len(catalog.labs) < 15:
        completion_issues.append("at least 15 labs are required")
    if unknown_profiles:
        completion_issues.append(
            "unknown validation profiles: " + ", ".join(unknown_profiles)
        )
    if unknown_practice_modules:
        completion_issues.append(
            "unknown practice module IDs: " + ", ".join(unknown_practice_modules)
        )
    if completion_issues:
        print("Content completion failed:", file=sys.stderr)
        for issue in completion_issues:
            print(f"- {issue}", file=sys.stderr)
        return 1
    print(
        "Content valid: "
        f"{len(catalog.modules)} modules, "
        f"{len(catalog.lessons)} lessons, "
        f"{len(catalog.quizzes)} quizzes ({question_count} questions), "
        f"{len(catalog.labs)} labs, "
        f"{len(catalog.glossary)} glossary terms."
    )
    print(
        f"Practice valid: {practice_track.metadata.id} with "
        f"{len(practice_track.days)} ordered days."
    )
    print(
        f"Project showcase valid: {project_showcase.id} with "
        f"{len(project_showcase.test_matrix)} test cases."
    )
    service = CurriculumService(PROJECT_ROOT / "content")
    for locale, translation in sorted(catalog.locales.items()):
        coverage = service.translation_coverage(locale)
        summary = ", ".join(
            f"{resource} {translated}/{total}"
            for resource, (translated, total) in coverage.items()
        )
        state = "complete" if translation.complete else "in progress"
        print(f"Locale {locale} ({state}): {summary}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
