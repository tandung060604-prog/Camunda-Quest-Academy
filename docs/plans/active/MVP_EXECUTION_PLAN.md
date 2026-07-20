# MVP Execution Plan

## Goal

Build the first complete local Camunda 7.24 LTS learning version of Camunda Quest Academy using a lightweight Python-only stack.

## User-visible outcome

A learner can create a profile, complete seeded lessons and quizzes, earn XP and badges, complete the Smart Lab Purchase Approval capstone, pass an assessment, and receive a locally verifiable PDF certificate.

## In scope

- FastAPI modular monolith
- Jinja2 pages
- Vanilla JavaScript
- SQLite
- Simulation Mode
- Curriculum seed
- Gamification
- Capstone
- Certificate
- Optional Camunda 7 REST health adapter
- Automated tests

## Out of scope

- Docker
- Node.js
- Full BPMN Modeler
- Full Unified EL/JUEL or FEEL engine
- Camunda engine installation
- Bundling a Java process engine or Java build toolchain
- Cloud deployment
- Multiplayer
- Public leaderboard

## Relevant context

Read:

- `AGENTS.md`
- `docs/CONTEXT_INDEX.md`
- `docs/PROJECT_SNAPSHOT.md`
- Domain source-of-truth files per milestone

## Dependency decision

Use only project-local `.venv`.

Initial runtime dependencies:

- fastapi
- uvicorn
- jinja2
- sqlalchemy
- pydantic-settings
- python-multipart
- httpx
- reportlab
- qrcode
- pillow

Initial development dependencies:

- pytest
- pytest-asyncio
- ruff
- mypy

Do not add more dependencies without documenting the need.

---

## Milestone 0 — Bootstrap and repository hygiene

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

- `fastapi`: required by the approved architecture for ASGI routing; the Python standard library does not provide a FastAPI-compatible web framework.
- `uvicorn`: required to serve the ASGI application; the Python standard library does not include an ASGI server.
- `jinja2`: required by the approved server-rendered frontend architecture; the standard library has no equivalent autoescaping template engine.
- `httpx`: required for in-process ASGI endpoint integration tests.
- `pytest`: required by the repository validation contract and provides the test runner used by the milestone.
- `ruff`: required by the repository lint validation contract; the standard library has no comparable project linter.

Database, settings, multipart, certificate, QR-code, image, async-test, and type-checking packages remain deferred until a milestone uses them.

### Files

- `.gitignore`
- `.env.example`
- `requirements.txt`
- `requirements-dev.txt`
- `app/main.py`
- `app/core/config.py`
- `tests/test_health.py`
- setup scripts

### Implementation

- Create source layout.
- Create FastAPI application.
- Add `/api/health`.
- Add minimal home page.
- Add SQLite path configuration.
- Add `.venv` setup scripts.

### Acceptance criteria

- Application starts with one Uvicorn process.
- Health endpoint returns success.
- No Docker or Node files.
- No global installation instruction.
- Tests and lint pass.

### Validation

```bash
python -m ruff check .
python -m pytest tests/test_health.py
python -m app.scripts.smoke_test
```

### Completion evidence

- Windows setup script created and reused a Python 3.12 project-local `.venv` successfully.
- `python -m ruff check .`: passed.
- `python -m pytest tests/test_health.py -q`: 4 passed.
- `python -m app.scripts.smoke_test`: passed against one Uvicorn process.
- Repository hygiene check found no Docker or Node build files and confirmed `.venv`, `.env`, and `var/` are ignored.

---

## Milestone 1 — Database and learner profile

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

- `sqlalchemy`: required by the approved persistence architecture for declarative models, sessions, transactions, constraints, and repository isolation. The standard-library `sqlite3` module would require duplicating these ORM and unit-of-work facilities.
- `mypy`: required by the repository application validation contract; the Python standard library does not provide a static type checker.

FastAPI's existing Pydantic dependency is sufficient for transport schemas. Settings remain implemented with the standard library, and URL-encoded onboarding forms are parsed without adding `python-multipart`.

### Context

- `docs/architecture/DATA_MODEL.md`
- `docs/contracts/API_CONTRACT.md`
- `app/AGENTS.md`

### Implementation

- SQLAlchemy engine and sessions.
- Profile, progress, stats, badge, activity models.
- Database initializer.
- Profile onboarding and dashboard shell.

### Acceptance criteria

- Create and retrieve local learner.
- SQLite file stored under `var/`.
- Dashboard loads for a learner.
- Transactions and errors tested.

### Completion evidence

- SQLAlchemy schema and initializer create `var/app.db` with SQLite foreign keys enabled.
- Profile create/get/patch API, onboarding, and learner dashboard are operational.
- Profile, initial stats, and activity creation is atomic; forced child failure rolls back the profile.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 24 source files.
- `python -m pytest -q`: 8 passed.
- `python -m app.scripts.smoke_test`: passed health, profile creation, and dashboard against one Uvicorn process.

---

## Milestone 2 — Curriculum and content seed

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

- `pyyaml`: required to parse the approved YAML module and front-matter format with nested lists and mappings. The Python standard library has no YAML parser, and a custom parser would duplicate a security-sensitive format implementation. Only `yaml.safe_load` is permitted.
- `types-pyyaml`: development-only type declarations required for the repository's mypy validation because PyYAML does not expose inline typing metadata. It adds no runtime behavior or infrastructure.

Lesson Markdown uses a small HTML-escaping standard-library renderer for the documented heading, paragraph, list, emphasis, and inline-code subset; no Markdown package is added.

### Context

- `content/AGENTS.md`
- `docs/product/CURRICULUM_MAP.md`
- `docs/contracts/CONTENT_SCHEMA.md`

### Implementation

- Content loader.
- Schema validation.
- Initial module manifest.
- At least one complete lesson, quiz, and lab per first three modules.
- Glossary seed.

### Acceptance criteria

- Content validation fails clearly on invalid references.
- Public quiz endpoint does not leak answers.
- Lesson page renders metadata and content.
- Module map shows lock state.

### Completion evidence

- Safe YAML/front-matter and JSON loader validates IDs, references, prerequisites, headings, XP totals, option answers, and path containment.
- Modules 0–2 each contain one complete Camunda 7 lesson, quiz, and lab; the glossary contains 15 terms.
- Public quiz and lab projections omit correct answers, explanations, and validation profiles.
- Learning map and lesson pages render seeded metadata and safely escaped content.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 36 source files.
- `python -m pytest -q`: 13 passed.
- `python -m app.scripts.validate_content`: 3 modules, 3 lessons, 3 quizzes, 3 labs, and 15 terms valid.
- `python -m app.scripts.smoke_test`: passed map, lesson, and safe quiz checks in one Uvicorn process.

---

## Milestone 3 — Quiz, lab, and feedback engines

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. JSON serialization, scoring, and validation use the Python standard library; persistence and transport reuse the existing SQLAlchemy, FastAPI, and Pydantic stack.

### Context

- `docs/product/ASSESSMENT_RULES.md`
- `docs/product/GAMIFICATION_RULES.md`

### Implementation

- Backend quiz scoring.
- Attempt history.
- Multi-level feedback.
- Lab validation profiles.
- Hint tracking.

### Acceptance criteria

- Wrong answers receive staged feedback.
- Correct answers remain hidden until submission.
- XP awarded once per eligible achievement.
- Required tests pass.

### Completion evidence

- Backend scoring validates complete option-ID submissions and stores immutable quiz attempt history separately from best score.
- Wrong answers progress through misconception, conceptual hint, similar example, and full-solution feedback; public curriculum payloads still omit every private field.
- Three allow-listed lab validation profiles return readable checks without evaluating learner input as code.
- Four-stage lab hints are persisted and remove only the no-hint bonus.
- Unique XP ledger keys prevent quiz, lab, and no-hint rewards from being awarded twice.
- Server-rendered quiz and lab pages provide usable forms, feedback, hints, and attempt history.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 45 source files.
- `python -m pytest -q`: 17 passed.
- `python -m app.scripts.validate_content`: 3 modules, 3 lessons, 3 quizzes, 3 labs, and 15 terms valid.
- `python -m app.scripts.smoke_test`: passed backend scoring, XP, and attempt-page checks in one Uvicorn process.

---

## Milestone 4 — Gamification and learning map

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. Level thresholds and badge/quest definitions are code-owned configuration; streak dates use the standard library with the fixed UTC+7 learning timezone, and persistence reuses SQLAlchemy.

### Implementation

- XP and levels.
- Badges.
- Daily quests.
- Streak.
- Skill tree.
- Accessible achievement feedback.

### Acceptance criteria

- Backend-authoritative unlocks.
- Refreshing pages does not duplicate XP.
- Reduced-motion behavior works.
- Sound remains off by default.

### Completion evidence

- Six level thresholds are code-owned, documented, and tested at boundary values.
- Twelve stable badge definitions seed idempotently; eligible learner badges use a unique composite key.
- Five daily quests derive from authoritative UTC+7 activity, attempt, and XP records.
- Meaningful actions update streak once per learning day, continue on adjacent days, and restart without punishment after a gap.
- Required lesson completion awards 20 XP once and returns accessible achievement feedback.
- Learner-aware skill-tree state calculates module completion and unlocks exclusively on the backend; locked assessments and lessons return `content_locked`.
- Dashboard and map show level name, next-level XP, streak, quests, badges, progress bars, and lock state; sound is off and reduced-motion CSS remains active.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 54 source files.
- `python -m pytest -q`: 22 passed.
- `python -m app.scripts.validate_content`: passed.
- `python -m app.scripts.smoke_test`: passed idempotent XP, badge, streak, and process-level UI checks.

---

## Milestone 5 — Learning playgrounds and simulator

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. Tokenization, limited expression parsing, deterministic decision-table matching, SVG presentation, and scenario simulation use the Python standard library plus the existing FastAPI/Pydantic/Jinja stack. Arbitrary Python evaluation is prohibited.

### Context

- `camunda/AGENTS.md`
- `docs/architecture/CAMUNDA_INTEGRATION.md`

### Implementation

- BPMN element trainer using HTML and SVG.
- Limited Unified EL/JUEL-style condition evaluator for BPMN exercises.
- Limited FEEL evaluator for DMN exercises.
- DMN table simulator.
- Token-based workflow simulator.
- Incident scenarios.

### Acceptance criteria

- Each tool states its supported scope.
- No arbitrary code execution.
- Simulation is never labeled as live Camunda.
- Invalid input has readable feedback.

### Completion evidence

- The semantic BPMN trainer renders eight accessible SVG element cards with correct-use and common-mistake guidance.
- Recursive-descent Unified EL/JUEL-style and FEEL evaluators accept only documented scalar boolean/comparison subsets and never call `eval` or `exec`.
- The bounded DMN simulator supports exact, comparison, comma-OR, interval, and wildcard tests with FIRST, UNIQUE, and COLLECT hit policies.
- The fixed Smart Lab Purchase workflow returns deterministic token traces for approved, rejected, timeout, and technical-incident paths and always reports a null engine instance.
- Incident scenarios distinguish failed jobs/external-task retries from BPMN errors and business rejection.
- Playground, API responses, and notices explicitly state Simulation Mode and deny any live connection or deployment.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 63 source files.
- `python -m pytest -q`: 28 passed, including unsupported-syntax and code-injection rejection.
- `python -m app.scripts.validate_content`: passed.
- `python -m app.scripts.smoke_test`: passed local-only workflow simulation in one Uvicorn process.

---

## Milestone 6 — Capstone

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. Eight bounded Pydantic submission models, deterministic Python rubric checks, JSON snapshots, and SQLAlchemy transactions are sufficient; no BPMN execution engine or modeling package is introduced.

### Implementation

- Eight milestones.
- Submission schemas.
- Rubric scoring.
- Feedback.
- Completion state.

### Acceptance criteria

- Smart Lab Purchase Approval covers all mandatory concepts.
- Capstone result is reproducible.
- Score calculation matches documented rubric.
- Incomplete mandatory elements block completion.

### Completion evidence

- Eight bounded milestone schemas cover every documented Camunda 7 capstone rubric category and total exactly 100 points.
- Code-owned weighted checks normalize and upsert current submissions; identical payloads reproduce identical scores and feedback.
- First-pass timestamps prevent milestone activity from being counted repeatedly across resubmissions.
- Overall validation requires all eight records, every mandatory check, and at least 80 points; a mandatory failure blocks completion even above 80.
- Successful completion awards 1000 XP and the Final Project Finisher badge once through existing idempotency ledgers.
- Server-rendered workspace exposes examples, current JSON, weighted feedback, overall gate state, and accessible validation results.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 72 source files.
- `python -m pytest -q`: 33 passed.
- `python -m app.scripts.validate_content`: passed.
- `python -m app.scripts.smoke_test`: passed all eight submissions and a reproducible 100-point completion in one Uvicorn process.

---

## Milestone 7 — Final assessment and certificates

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

- `reportlab==4.4.3`: required to generate a structured, verifiable PDF certificate; the Python standard library has no PDF layout or font engine.
- `qrcode[pil]==8.2`: required to encode the local verification URL as a standards-compatible QR image; the standard library has no QR encoder.
- `pillow==12.3.0`: installed inside `.venv` as the image backend required by ReportLab/qrcode; it is not used for arbitrary image processing.

Eligibility, weighted scoring, HMAC verification, classification, and filesystem containment use the standard library and existing SQLAlchemy/Pydantic stack.

### Context

- `docs/product/ASSESSMENT_RULES.md`
- `docs/product/CERTIFICATE_RULES.md`

### Implementation

- Weighted final score.
- Eligibility service.
- Certificate record.
- ReportLab PDF.
- QR code.
- Verification page.

### Acceptance criteria

- Ineligible learners are rejected.
- PDF generation succeeds.
- Verification reports valid, revoked, or not found.
- Disclaimer appears in PDF and verification page.

### Completion evidence

- Ten private-answer questions are projected safely, scored only on the backend, and stored as immutable attempts with a separate best score.
- Eligibility applies the documented 20/30/20/10/20 weights plus required-lesson, quiz, lab, final-assessment, capstone, and total-score gates.
- Certificate issuance is idempotent, writes only beneath the configured local directory, and records a stable learner/course/result snapshot.
- SHA-256 HMAC verification reports `valid`, `revoked`, `invalid`, and `not_found` without storing or returning the configured secret.
- The one-page ReportLab PDF supports Vietnamese learner names and includes a QR verification URL and exact independent-course disclaimer.
- Rendered PDF visual QA passed typography, clipping, QR clarity, and disclaimer-legibility checks.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 84 source files.
- `python -m pytest -q`: 38 passed.
- `python -m app.scripts.validate_content`: passed.
- `python -m app.scripts.smoke_test`: passed the complete course-to-certificate journey in one Uvicorn process.

---

## Milestone 8 — Optional Live Camunda 7 adapter

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. The Python standard library provides bounded HTTP,
Basic authentication, JSON encoding, multipart construction, URL parsing, and
XML parsing. The adapter uses the existing FastAPI/Pydantic stack at its local
API boundary and does not introduce a background worker.

### Implementation

- Disabled-by-default settings.
- Camunda 7 REST engine-list health check.
- REST client with timeout and optional Basic authentication.
- Deploy, start-process-by-definition-key, and correlate-message adapters.
- External-task fetch-and-lock learning adapter.
- Friendly errors.

### Acceptance criteria

- Core website works with integration disabled.
- No automatic installation.
- Failed connection never returns fake success.
- Secrets do not appear in logs or templates.

### Completion evidence

- Disabled health states explicitly confirm that no connection or deployment occurred and keep Simulation available.
- Enabled health maps `GET /engine`; invalid configuration, connection failures, malformed responses, redirects, and upstream HTTP errors never become fake success.
- Deployment validates a 1 MB BPMN XML boundary, rejects DTD/entities, verifies unique kebab-case process IDs, and builds Camunda-compatible multipart data.
- Process start, message correlation, and external-task fetch/complete/BPMN-error/failure calls map bounded scalar-only payloads to fixed `engine-rest` paths.
- Basic credentials exist only in the outbound Authorization header; public errors exclude configured URLs, secrets, exception strings, and upstream bodies.
- The playground displays the real optional-adapter state without adding a fake live-action control.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 90 source files.
- `python -m pytest -q`: 44 passed.
- `python -m app.scripts.validate_content`: passed.
- `python -m app.scripts.smoke_test`: passed with the adapter explicitly disabled in one Uvicorn process.

---

## Milestone 9 — Quality and completion

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is planned. Content generation and validation reuse YAML/JSON,
the existing loader, Pydantic schemas, and standard-library accessibility and
route checks. Boss scoring reuses SQLAlchemy and the current assessment engine.

### Implementation

- Full tests.
- Content completeness.
- Accessibility review.
- Broken-route smoke tests.
- Documentation.
- Seed at least 45 lessons, 80 questions, and 15 labs.

### Final validation

```bash
python -m ruff check .
python -m mypy app
python -m pytest
python -m app.scripts.validate_content
python -m app.scripts.smoke_test
```

### Completion evidence

- Deterministic content seeding expands the catalog to 12 modules, 45 lessons, 12 quizzes with 81 questions, and 15 labs.
- Content validation enforces the minimum volume and verifies every lab validation profile is allow-listed.
- Three five-question boss challenges hide answers, score on the backend, persist immutable attempts, award 300 XP once, and raise a perfect weighted score to 100.
- Server-rendered boss workflows expose the new assessment component without client-authoritative scores or XP.
- Page quality tests cover core routes, semantic main/title/live regions, absence of inline click handlers, keyboard focus, reduced motion, and 404 behavior.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 92 source files.
- `python -m pytest -q`: 47 passed.
- `python -m app.scripts.validate_content`: 12 modules, 45 lessons, 81 questions, and 15 labs valid.
- `python -m app.scripts.smoke_test`: complete course-to-certificate journey passed in one Uvicorn process with Live Camunda disabled.

## Progress

- [x] Milestone 0
- [x] Milestone 1
- [x] Milestone 2
- [x] Milestone 3
- [x] Milestone 4
- [x] Milestone 5
- [x] Milestone 6
- [x] Milestone 7
- [x] Milestone 8
- [x] Milestone 9
- [x] Milestone 10
- [x] Milestone 11
- [x] Milestone 12
- [x] Milestone 13
- [x] Milestone 14
- [x] Milestone 15
- [x] Milestone 16
- [x] Milestone 17
- [x] Milestone 18

---

## Milestone 10 — Bilingual academic cultivation experience

### Status

Completed on 2026-07-18.

### Milestone dependency rationale

No new package is required. Locale persistence, generated interface tones,
SVG token animation, and ascension effects use vanilla JavaScript, Web Audio,
inline SVG, and CSS. Cultivation rank remains a backend projection of the
existing authoritative XP thresholds.

### Implementation

- Vietnamese/English interface toggle with local persistence.
- Academic visual system with readable serif headings and restrained effects.
- Animated BPMN learning diagram that stops under reduced-motion.
- Opt-in generated sound cues, off by default.
- XP-derived cultivation realms and accessible ascension feedback.

### Acceptance criteria

- Core navigation and learner dashboard can switch between Vietnamese and English.
- No locale switch changes scores, XP, or persisted learning records.
- Sound requires an explicit user opt-in and has a visible off state.
- Animation remains decorative and reduced-motion disables it.
- Cultivation rank is calculated only from backend-authoritative XP.

### Completion evidence

- The shared server-rendered shell, home page, onboarding, learning map, lesson,
  dashboard, and Simulation Playground expose persisted Vietnamese/English UI
  controls without changing learner records.
- Dashboard quests, badges, cultivation ranks, and core actions have Vietnamese
  presentation copy while retaining Camunda 7 terminology where useful.
- The home BPMN token plate and eight playground symbols animate with CSS and
  stop under `prefers-reduced-motion`.
- Web Audio tones are generated only after explicit opt-in and remain off by
  default; the compact control retains an accessible state label.
- Browser QA verified VI/EN switching, the sound state, responsive academic
  layouts, cultivation progress, and zero console errors.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 92 source files.
- `python -m pytest -q`: 48 passed.
- `python -m app.scripts.validate_content`: 12 modules, 45 lessons, 81
  questions, 15 labs, and 15 glossary terms valid.
- `python -m app.scripts.smoke_test`: complete local course-to-certificate
  journey passed with Live Camunda disabled.

---

## Post-MVP upgrade sequence

The core MVP is complete. Follow-on work proceeds one verified milestone at a
time and preserves Simulation Mode, the Python-only runtime, and backend-owned
learning authority.

### Milestone 11 — Guided BPMN Workshop

#### Status

Completed on 2026-07-18.

#### Milestone dependency rationale

No new package is required. A bounded BPMN blueprint, deterministic semantic
checks, and an accessible editor can use Pydantic, the existing simulation
service, Jinja2, vanilla JavaScript, HTML, and CSS. This is deliberately not a
full BPMN Modeler replacement and does not execute or deploy a process.

#### Implementation

- Add a bounded backend contract for a linear BPMN teaching blueprint.
- Validate start/end placement, activity presence, gateway placement, and
  participant/message-flow semantics using stable check codes.
- Add an accessible click-and-keyboard workshop to the Simulation Playground.
- Provide Vietnamese-first guidance with an English presentation variant.
- Keep validation explicitly labeled as local Simulation Mode.

#### Acceptance criteria

- Learners can add, reorder, rename, and remove supported BPMN elements.
- A complete basic path receives deterministic backend validation.
- Invalid structures receive actionable Vietnamese feedback without claiming
  BPMN XML execution or Camunda deployment.
- The workshop remains usable with keyboard controls and without drag-and-drop.
- API, page, accessibility, content, and process smoke checks pass.

#### Completion evidence

- A bounded API accepts 2–14 supported nodes and 1–28 Sequence Flows and
  rejects duplicate IDs or unknown references with stable errors.
- Eight deterministic checks cover Start/End events, actual work, unique flows,
  boundary rules, connected nodes, gateway semantics, and reachability.
- The Vietnamese-first workshop supports adding, renaming, reordering, and
  removing nodes plus conditional/default Sequence Flow editing using native
  controls; English presentation copy remains available.
- Validation responses remain local Simulation Mode, expose no engine instance,
  and explicitly deny XML execution or deployment.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 93 source files.
- `python -m pytest`: 53 passed.
- `python -m app.scripts.validate_content`: 12 modules, 45 lessons, 81
  questions, 15 labs, and 15 glossary terms valid.
- `python -m app.scripts.smoke_test`: complete local course-to-certificate
  journey passed with Live Camunda disabled.

### Planned follow-on milestones

- Milestone 13 — Competency-gated cultivation progression and adaptive review.
- Milestone 14 — Dynamic BPMN practice stage.
- Milestone 15 — Academic scroll lesson experience.
- Milestone 16 — Learner sanctuary and earned artifacts.
- Milestone 17 — Contextual audio and performance controls.
- Milestone 18 — Local accounts, explicit region completion, and instructor
  insights.
- Milestone 19 — Guarded optional Live Camunda 7 practice bridge.

### Milestone 12 — Fully bilingual curriculum

#### Status

Completed on 2026-07-18.

#### Milestone dependency rationale

No new package is required. A validated local translation overlay can reuse
JSON, the existing safe Markdown renderer, Pydantic, and Jinja2. Stable lesson,
question, option, lab, prerequisite, scoring, and XP identifiers remain defined
only by the canonical curriculum and cannot be changed by a translation.

#### Implementation

- Extend the manifest with validated locale-pack references and completeness
  declarations.
- Localize module, lesson, quiz, private quiz-feedback, lab, and glossary
  presentation fields while preserving canonical IDs and private-answer rules.
- Make HTML and curriculum APIs locale-aware without storing locale in learner
  progress.
- Reload source-authored pages on locale change while preserving learner and
  route query parameters.
- Translate the curriculum in verified module batches; claim completion only
  when loader-enforced coverage reaches 100%.

#### Acceptance criteria

- Unknown translation IDs, altered option IDs, or missing fields in a declared
  complete pack fail content validation.
- Vietnamese lesson Markdown uses the supported safe renderer and required
  Vietnamese section headings.
- Public quiz projections remain unable to expose correct answers or private
  feedback in either locale.
- Quiz scoring stays canonical while newly produced feedback uses the requested
  locale.
- Existing learner progress, XP, badges, and certificate eligibility are locale
  independent.

#### Completion evidence

- `content/manifest.yaml` declares a complete `vi` locale pack whose canonical
  ID coverage is enforced by the loader.
- Vietnamese coverage is 12/12 modules, 45/45 lessons, 12/12 quizzes with
  81/81 localized question and private-feedback paths, 15/15 labs, and 15/15
  glossary terms.
- Missing complete-pack content, unknown IDs, and changed quiz option IDs fail
  validation; localized Markdown uses the safe renderer and required headings.
- Curriculum APIs retain canonical English by default and accept
  `?locale=vi`; learning pages render Vietnamese first and preserve locale in
  links and submissions.
- Quiz and lab scoring remains canonical while newly returned feedback, checks,
  and hints use the requested locale; public projections still omit private
  answers and validation profiles.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 94 source files.
- `python -m pytest`: 58 passed.
- `python -m app.scripts.validate_content`: complete Vietnamese coverage and
  all canonical content valid.
- `python -m app.scripts.smoke_test`: the complete local course-to-certificate
  journey passed with Vietnamese and English lesson rendering and Live Camunda
  disabled.

### Milestone 13 — Competency-gated cultivation journey

#### Status

Completed on 2026-07-19.

#### Milestone dependency rationale

No new package is required. Readiness, review recommendations, and map state are
derived from existing authoritative lesson, quiz, lab, XP, and module records.
The visual journey uses Jinja2, CSS, and bounded vanilla JavaScript effects.

#### Implementation

- Present twelve curriculum modules as an accessible mountain-path journey.
- Derive ascension readiness from XP plus completed learning evidence.
- Explain every unmet cultivation gate and recommend the next review action.
- Celebrate only a backend-confirmed level transition; never let the browser
  award XP, scores, or progression.

#### Acceptance criteria

- Every map region remains reachable by keyboard and understandable without
  animation.
- XP alone cannot make the interface claim competency readiness.
- The backend returns stable readiness requirements and an adaptive next action.
- Reduced motion removes travel and breakthrough animation.

#### Completion evidence

- The backend separates XP-derived academic level from a persisted cultivation
  realm and requires both XP and code-owned module-mastery gates.
- A payload-free breakthrough endpoint records only the next confirmed realm;
  unmet gates return `cultivation_gate_not_ready` and award no XP.
- The responsive twelve-region mountain path exposes sealed, available, and
  mastered states plus adaptive links using semantic server-rendered HTML.
- Dashboard and map celebrations use only backend-confirmed realm transitions;
  all motion stops under reduced-motion preferences.
- Targeted Ruff, MyPy, 11 gamification/page-quality tests, and the complete
  process-level smoke journey passed.

### Milestone 14 — Dynamic BPMN practice stage

#### Status

Completed on 2026-07-19.

#### Implementation

- Add step, autoplay, pause, and replay controls to bounded Simulation Mode.
- Visualize token, wait state, branch decision, completion, and incident state.
- Preserve BPMN symbol semantics beneath the cultivation presentation.

#### Completion evidence

- The fixed Smart Lab form now opens a responsive, horizontally navigable trace
  stage only after the backend returns its deterministic result.
- Step, play, pause, replay, Arrow Left, Arrow Right, and Space controls advance
  only through the returned trace and never compute routing in the browser.
- Wait states, gateway decisions, completed work, End Events, and technical
  incidents receive distinct accessible states and bilingual explanations.
- Reduced-motion preference disables timed playback and smooth token travel.
- Targeted Ruff, MyPy, 15 simulation/page-quality tests, and the complete
  process-level smoke journey passed.

### Milestone 15 — Academic scroll lesson experience

#### Status

Completed on 2026-07-19.

#### Implementation

- Add a semantic lesson table of contents and reading-progress rail.
- Present examples, knowledge checks, and challenges as distinct study plates.
- Keep calligraphy decorative while body, code, and BPMN text remain readable.

#### Completion evidence

- Every server-rendered lesson remains readable without JavaScript and gains a
  parchment-scroll cover, academic objective plate, and responsive reading
  layout.
- Progressive enhancement groups validated headings into landmarked study
  plates, builds a linked table of contents, and tracks the active section.
- Reading progress is device presentation only and cannot mark a lesson
  complete or award XP.
- Story, concept, everyday example, Camunda example, knowledge check, challenge,
  and summary receive distinct but restrained scholarly treatments.
- Targeted Ruff, MyPy, 21 curriculum/gamification/page-quality tests, and the
  complete process-level smoke journey passed.

### Milestone 16 — Learner sanctuary and earned artifacts

#### Status

Completed on 2026-07-19.

#### Implementation

- Reframe the dashboard as a scholarly cultivation sanctuary.
- Derive artifact ownership from existing backend-authoritative achievements.
- Never add random drops, paid boosts, or inventory state unrelated to learning.

#### Completion evidence

- Dashboard is reframed as a responsive Động phủ with the local ink-wash vista,
  current realm, academic rank, study rhythm, scholarly seals, and clear routes
  back into learning.
- Six code-owned artifacts map one-to-one to existing backend badge slugs and
  have no inventory table, random drop, trade, boost, or scoring effect.
- Locked and unlocked artifact states are derived on every gamification read;
  direct badge-state tests prove the browser cannot claim ownership.
- Calligraphy remains limited to decorative seals and display treatments while
  descriptions and controls keep readable typography.
- Targeted Ruff, MyPy, 14 gamification/page-quality tests, and the complete
  process-level smoke journey passed.

### Milestone 17 — Contextual audio and performance controls

#### Status

Completed on 2026-07-19.

#### Implementation

- Add separate ambience and effect levels with explicit opt-in.
- Use semantic cues for completion, validation, incident, and breakthrough.
- Add a persisted low-effects mode in addition to operating-system reduced
  motion, without changing any learning behavior.

#### Completion evidence

- The shared header exposes separate persisted ambience and semantic-effect
  levels inside native controls while sound remains disabled by default.
- Synthesized cues distinguish ordinary interaction, token waiting, technical
  incident, End Event, and breakthrough without loading external media.
- Low-effects mode is device-local, stops decorative animation and timed token
  playback, removes expensive effects, and leaves content and keyboard control
  intact.
- Operating-system reduced motion continues to work independently.
- Targeted Ruff, MyPy, 24 quality/simulation/gamification tests, and the complete
  process-level smoke journey passed.

### Milestones 13–17 final validation

- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 94 source files.
- `python -m pytest`: 63 passed.
- `python -m app.scripts.validate_content`: canonical curriculum and complete
  Vietnamese locale pack passed.
- `python -m app.scripts.smoke_test`: complete local course-to-certificate
  journey passed with Simulation Mode available and Live Camunda disabled.

## Active post-MVP enhancement — Đạo giới học tập

### Status

Completed on 2026-07-19.

### Implementation

- Add bilingual academy-authored Đạo ngôn to the shared shell without
  misattributing modern copy to historical Taoist sources.
- Add an original brush-shaped fine-pointer enhancement while preserving the
  native cursor for touch, coarse-pointer, keyboard, and low-effects use.
- Reframe the existing backend-authoritative twelve-region learning map as an
  original xianxia adventure atlas with a journey HUD, current-position marker,
  sealed/mastered states, and the existing accessible links and progress bars.
- Extend opt-in synthesized ambience with an original sparse pentatonic flute,
  temple resonance, water, wind, and meditation bell texture. Do not download,
  embed, stream, or imitate the melody of a referenced YouTube recording.

### Acceptance criteria

- Quotes and controls are bilingual, keyboard accessible, and readable without
  animation.
- The custom pointer never replaces touch input and turns off in low-effects
  mode.
- Map progress remains a presentation of backend-confirmed state; browser code
  cannot unlock a region or award completion.
- Audio remains off by default, local-only, and gated by explicit user opt-in.

### Completion evidence

- The shared shell renders nine bilingual Camunda Quest reflections with a
  manual native-button control and no historical-source attribution.
- Fine-pointer devices gain a CSS brush cursor; touch, text inputs, keyboard
  navigation, reduced motion, and low-effects behavior remain intact.
- The map view receives a service-owned overview projection and renders the
  twelve authoritative module states as a responsive serpentine adventure
  atlas with HUD, current-position beacon, legend, and locate control.
- Web Audio adds four original sparse pentatonic phrases and temple resonance
  without media files, network playback, autoplay, or use of the referenced
  recording.
- Ruff, MyPy for 94 source files, 65 tests, complete bilingual content
  validation, and the full process-level smoke journey passed.

## Active post-MVP enhancement — Động phủ toàn cảnh

### Status

Completed on 2026-07-19.

### Implementation

- Give the learner dashboard a page-specific wide canvas and responsive bento
  composition without changing the width or reading rhythm of lesson pages.
- Apply reusable ink-wash hover layers to meaningful dashboard blocks and play
  a short, throttled local semantic tone only when sound is already enabled.
- Progressively reveal dashboard regions with IntersectionObserver while
  keeping all server-rendered content present and usable without JavaScript.

### Acceptance criteria

- The dashboard uses substantially more horizontal space on wide displays and
  returns to one-column reading order on narrow screens.
- Hover effects work with keyboard focus, never obscure text, and add no sound
  unless the learner has explicitly enabled sound.
- Scroll reveals do not hide content when JavaScript is unavailable and are
  disabled by reduced-motion or low-effects preferences.

### Completion evidence

- The dashboard opts into a 108rem page canvas with a 104rem sanctuary and
  responsive twelve-column bento composition while other page widths remain
  unchanged.
- Hero, cultivation, statistic, artifact, quest, badge, and route blocks expose
  bounded ink-interaction markers. A generated decorative layer follows the
  pointer position and keyboard focus without changing content state.
- Nine throttled semantic hover pitches use the existing effect level and play
  only after the existing explicit sound opt-in.
- IntersectionObserver reveals ten major dashboard regions once; progressive
  fallback, reduced motion, and low-effects paths show them immediately.
- Ruff, MyPy for 94 source files, 66 tests, complete bilingual content
  validation, and the full process-level smoke journey passed.

## Milestone 18 — Local accounts, explicit region completion, and instructor insights

### Status

Completed on 2026-07-20.

### Milestone dependency rationale

No new package is required. Password derivation uses the standard-library
`hashlib.scrypt`, session tokens use `secrets`, JSON, HMAC-SHA256, and bounded
expiry timestamps, and the existing FastAPI response/cookie APIs provide the
local login flow. SQLAlchemy, Jinja2, SQLite, and the existing curriculum and
gamification services are sufficient for account persistence, administration,
leaderboard projections, and learner statistics.

### Implementation

- Add local username/password accounts linked one-to-one with learner profiles.
- Keep password hashes and signed HTTP-only session cookies server-owned; never
  persist or return plaintext credentials.
- Make onboarding create the learner profile, initial statistics, and learner
  account atomically, then sign the learner in.
- Add login/logout and retain the signed-in learner context across shared
  navigation.
- Show an authoritative checklist for every learning region: required lessons,
  linked quizzes, and required labs, with pass/completion state and the next
  incomplete action.
- After a region becomes mastered, present the newly unlocked next region as
  the primary continuation action.
- Add a command for creating or updating a local administrator account. The
  administrator has its own learner profile and may open all curriculum regions
  while scores and completion evidence remain backend-calculated.
- Add a protected admin dashboard with aggregate learner statistics and an
  XP-ranked leaderboard derived from persisted records.

### Acceptance criteria

- A newly registered learner can log out, log in again, and recover the same
  profile and learning progress.
- Duplicate usernames, invalid credentials, expired/tampered cookies, and
  non-admin access to administration use stable errors or safe redirects.
- Every available region explains exactly which lessons, quizzes, and labs are
  required and which item should be completed next.
- Passing the final missing requirement immediately marks the region mastered
  and offers the first action in the next unlocked region.
- The local administrator can study every lesson without making locked content
  available to ordinary learners.
- The admin dashboard reports user counts, attempt/pass statistics, total XP,
  completed regions, recent activity, and a deterministic leaderboard.
- Existing Simulation Mode behavior remains the default and Live Camunda 7
  remains optional and disabled unless configured.
- Targeted auth, progression, admin, and page tests pass before the complete
  repository validation and process smoke journey.

### Completion evidence

- New onboarding creates the learner profile, initial statistics, creation
  activity, and scrypt-backed local account in one transaction, then sets a
  bounded signed HTTP-only session cookie.
- Logout/login restores the same learner ID and profile. A signed-in profile
  editing page persists display name, email, and avatar changes to SQLite.
- Tampered cookies are treated as signed out, duplicate usernames receive a
  readable error, and learner accounts receive HTTP 403 from administrator
  pages and JSON endpoints.
- Every region exposes an ordered server-owned checklist of required lessons,
  linked quizzes, and required labs. The next incomplete task is explicit; a
  mastered region links directly to the next unlocked region.
- The administrator account has its own learner profile and can open all twelve
  regions without receiving synthetic completion, scores, XP, badges, or
  mastery.
- The protected admin dashboard reports profile/account totals, XP, completed
  lessons and regions, quiz/lab attempt and pass rates, certificates, recent
  activity, and a deterministic XP leaderboard.
- In-app browser QA verified local admin login, all-region availability,
  checklist presentation, responsive admin layout, compact account navigation,
  and zero console errors.
- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 110 source files.
- `python -m pytest`: 69 passed.
- `python -m app.scripts.validate_content`: 12 modules, 45 lessons, 81 quiz
  questions, 15 labs, and complete Vietnamese coverage passed.
- `python -m app.scripts.smoke_test`: the complete local course-to-certificate
  journey passed with the optional Live Camunda adapter disabled.
