# Camunda Quest Academy — Agent Instructions

## Mission

Build a lightweight, local-first, gamified Camunda 7 learning website that helps a beginner progress from BPMN fundamentals to completing a practical Camunda 7 workflow project and receiving a local course-completion certificate.

## Non-negotiable environment rules

1. Use Python only for the application runtime.
2. Create and use a project-local virtual environment named `.venv`.
3. Install every Python package inside `.venv`.
4. Never install Python packages globally.
5. Do not use Conda, Poetry, Pipenv, Docker, Kubernetes, WSL containers, virtual machines, Redis, PostgreSQL, Elasticsearch, or external paid services.
6. Do not add Node.js, npm, pnpm, yarn, React, Vue, Angular, or a JavaScript build pipeline.
7. Use SQLite for local persistence.
8. Use FastAPI, Jinja2 templates, vanilla JavaScript, and plain CSS.
9. Keep Simulation Mode as the default. Live Camunda 7 REST integration must remain optional and disabled unless configured.
10. Do not automatically download or start a Camunda engine.
11. Prefer standard-library solutions before adding dependencies.
12. Before adding a package, explain why the standard library and existing dependencies are insufficient.
13. Keep the installed dependency set small.

## Read-first protocol

Before changing code:

1. Read `docs/CONTEXT_INDEX.md`.
2. Identify the affected domain.
3. Read the nearest nested `AGENTS.md`.
4. Read only the mapped source-of-truth documents.
5. Search for existing symbols and files before creating new ones.
6. Do not recursively scan the repository unless the task explicitly requires repository-wide analysis.

## Sources of truth

- Product scope: `docs/product/PRODUCT_SCOPE.md`
- Curriculum: `docs/product/CURRICULUM_MAP.md`
- Gamification: `docs/product/GAMIFICATION_RULES.md`
- Assessment: `docs/product/ASSESSMENT_RULES.md`
- Certificate: `docs/product/CERTIFICATE_RULES.md`
- Architecture: `docs/architecture/SYSTEM_OVERVIEW.md`
- Data model: `docs/architecture/DATA_MODEL.md`
- API: `docs/contracts/API_CONTRACT.md`
- Content format: `docs/contracts/CONTENT_SCHEMA.md`
- Commands: `docs/operations/COMMANDS.md`
- Current status: `docs/status/CURRENT_STATE.md`
- Active plan: `docs/plans/active/MVP_EXECUTION_PLAN.md`

Do not duplicate these rules in unrelated files.

## Scope control

- Keep changes limited to the requested milestone.
- Do not perform unrelated refactors.
- Do not create duplicate services, templates, helpers, schemas, routes, or documentation.
- Do not rename public routes or data fields without updating contracts and tests.
- Do not add a new dependency until existing code and the standard library have been checked.
- Keep business logic out of route handlers and templates.
- Do not implement fake buttons or pretend that Simulation Mode is a live Camunda engine.

## Repository hygiene

Never commit:

- `.venv/`
- `.env`
- SQLite runtime databases
- cache directories
- generated certificates
- test reports
- coverage output
- temporary uploads
- secrets
- local Camunda credentials

Keep generated files under `var/`, which must be ignored by Git.

## Validation

Run the smallest applicable validation first.

```bash
# From repository root after activating .venv
python -m ruff check .
python -m mypy app
python -m pytest
python -m app.scripts.validate_content
```

Before declaring a milestone complete, also run:

```bash
python -m app.scripts.smoke_test
```

## Documentation updates

Update documentation only when its source of truth changes.

- Architecture change: create or update an ADR.
- API change: update `docs/contracts/API_CONTRACT.md`.
- Schema change: update `docs/architecture/DATA_MODEL.md`.
- Curriculum change: update `docs/product/CURRICULUM_MAP.md`.
- Completed milestone: update `docs/status/CURRENT_STATE.md`.
- New real limitation: update `docs/status/KNOWN_ISSUES.md`.

## Long-running work

For tasks affecting three or more domains, update the active execution plan before editing source code. Complete one milestone at a time and validate it before continuing.
