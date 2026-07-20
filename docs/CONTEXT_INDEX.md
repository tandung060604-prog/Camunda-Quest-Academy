# Context Index

Read this file after the root `AGENTS.md`.

## Task-to-document map

| Task | Read |
|---|---|
| Product behavior | `docs/product/PRODUCT_SCOPE.md` |
| Course modules | `docs/product/CURRICULUM_MAP.md`, `content/AGENTS.md` |
| XP, levels, badges | `docs/product/GAMIFICATION_RULES.md` |
| Quiz and capstone scoring | `docs/product/ASSESSMENT_RULES.md` |
| Certificate issue or verification | `docs/product/CERTIFICATE_RULES.md` |
| Overall architecture | `docs/architecture/SYSTEM_OVERVIEW.md` |
| HTML/CSS/JS pages | `app/AGENTS.md`, `docs/architecture/FRONTEND_ARCHITECTURE.md` |
| FastAPI service | `app/AGENTS.md`, `docs/architecture/BACKEND_ARCHITECTURE.md` |
| SQLite schema | `docs/architecture/DATA_MODEL.md` |
| JSON or HTML endpoints | `docs/contracts/API_CONTRACT.md` |
| Lesson, quiz, lab files | `content/AGENTS.md`, `docs/contracts/CONTENT_SCHEMA.md` |
| Simulation or Camunda adapter | `camunda/AGENTS.md`, `docs/architecture/CAMUNDA_INTEGRATION.md` |
| Setup | `docs/operations/LOCAL_SETUP.md` |
| Commands | `docs/operations/COMMANDS.md` |
| Tests | `docs/operations/TESTING.md` |
| Current progress | `docs/status/CURRENT_STATE.md` |
| Active implementation | `docs/plans/active/MVP_EXECUTION_PLAN.md` |
| 14-day practice, quiz/lab redesign, project showcase | `docs/plans/active/PRACTICE_TRACK_QUIZ_PROJECT_SHOWCASE_PLAN.md` |

## Repository responsibilities

- `app/`: application source.
- `content/`: curriculum and glossary.
- `camunda/`: sample BPMN, DMN, forms, and optional integration assets.
- `tests/`: automated tests and fixtures.
- `docs/`: project memory and sources of truth.
- `.agents/skills/`: reusable Codex workflows.
- `var/`: runtime data; never commit.

## Do not scan by default

- `.venv/`
- `var/`
- `__pycache__/`
- `.pytest_cache/`
- `.mypy_cache/`
- `.ruff_cache/`
- generated PDF files
- coverage output
- IDE metadata
