# Current State

Last updated: 2026-07-21

## Working

- Project-memory documentation kit exists.
- Product, curriculum, and architecture target Camunda 7.24 LTS.
- Environment constraints are defined.
- MVP execution plan exists.
- Codex start prompt exists.
- Project-local Python 3.12 `.venv` setup works on Windows and is ignored by Git.
- FastAPI application starts as one Uvicorn process.
- Minimal server-rendered Camunda 7 home page loads.
- `GET /api/health` returns the default Simulation Mode status.
- SQLite runtime path is configured under `var/app.db` without creating the schema early.
- Targeted tests, Ruff lint, and the process-level smoke test pass.
- SQLAlchemy initializes the SQLite schema under `var/app.db` with foreign keys enabled.
- Learner profile create/get/patch APIs use stable errors and service-owned transactions.
- Local learner registration now creates a username/password account, profile,
  initial statistics, and creation activity atomically.
- Passwords are stored only as salted standard-library scrypt hashes. Bounded
  HMAC-signed HTTP-only cookies restore the same learner after logout/login,
  and tampered cookies are rejected.
- Signed-in learners can edit and persist display name, email, and avatar from
  the account profile page; shared navigation retains their learner context.
- Onboarding creates a local learner and redirects to a working learner dashboard.
- Initial learner stats and profile activity are created atomically.
- File-backed curriculum loading validates safe YAML/JSON paths, references, prerequisites, headings, XP totals, quiz options, locale-pack IDs, and declared translation completeness.
- The canonical curriculum contains 12 Camunda 7 modules, 45 lessons, 12
  private-answer quizzes with exactly 120 questions, and 15 optional validated
  labs whose history and XP remain supported.
- Every module quiz validates exactly three foundation, five scenario, and two
  debugging questions; the public safe projection exposes category but never
  answers or explanations.
- The complete Vietnamese locale pack covers 12/12 modules, 45/45 lessons,
  120/120 quiz questions and private feedback paths, 15/15 labs, and 15/15
  glossary terms while preserving canonical IDs and scoring.
- Learning pages default to Vietnamese, support an English server-rendered
  variant, and preserve learner/query context when locale changes.
- Practice overview, submission, and administrator-review controls preserve the
  selected Vietnamese/English locale; mentor-authored task briefs remain
  explicitly Vietnamese-first.
- Lesson pages use a responsive academic-scroll layout with an objective plate,
  linked table of contents, active-section tracking, reading progress, and
  visually distinct story, concept, example, knowledge-check, challenge, and
  summary study plates.
- The public quiz/lab APIs exclude answer explanations and validation profiles.
- The learning map shows static prerequisite lock state and lesson pages render safe content.
- A 15-term Camunda 7 glossary is validated with the content seed.
- Quiz submissions are scored on the backend with immutable attempt history and separate best score.
- Wrong quiz answers receive four-stage feedback without public answer leakage.
- Labs use private allow-listed validators with readable checks and four-stage persisted hints; newly returned lab checks and hints follow the requested locale.
- Quiz-question, first-quiz-pass, lab, practice-day, practice-completion, and
  no-hint XP awards are idempotent through a unique XP ledger.
- Server-rendered quiz and lab workflows support submission, feedback, hints, and history.
- Six documented XP levels are calculated and cached by the backend.
- Twelve badges seed with stable IDs and earned badges are idempotent.
- Five daily quests derive from the current UTC+7 learning-day ledger; the
  primary practice quest advances the reviewed 14-stage track instead of
  requiring a legacy lab.
- Meaningful actions maintain a no-punishment daily streak.
- Required lesson completion awards XP once and returns accessible achievement feedback.
- Learner-aware map progress and content unlocks are enforced by backend completion rules.
- Every learner-aware region now explains its complete gate with an ordered
  checklist of required lessons and linked quizzes. Optional labs stay
  available from lesson pages but do not block mastery. The next
  incomplete task is explicit, and a mastered region links to the next newly
  unlocked region.
- Dashboard shows levels, next-level XP, quests, streak, badges, and sound-off/reduced-motion behavior.
- Dashboard is now a responsive Động phủ with an ink-wash study vista,
  cultivation gate, jade-slip statistics, daily practice board, seal cabinet,
  and six badge-derived scholarly artifacts.
- The Động phủ now uses a page-specific wide canvas rather than inheriting the
  old 48rem dashboard cap, with a responsive twelve-column bento overview,
  richer statistics, wider artifact shelves, and diversified practice/seal
  layouts.
- Meaningful dashboard cards gain pointer-positioned ink-wash hover layers and
  throttled local tones only after sound opt-in. Dashboard regions reveal once
  as they enter the viewport, while no-JavaScript, reduced-motion, and
  low-effects paths keep every block immediately visible.
- BPMN Brush, Gateway Compass, Variable Jade Slip, Timer Disc, Cockpit Lantern,
  and Camunda Quest Seal are read-only competency projections with no random
  drops or independent inventory state.
- The shared interface defaults to Vietnamese and can switch locally between Vietnamese and English without changing backend learning state.
- The academic jade-and-gold visual system includes a responsive scholarly shell, a moving BPMN token plate, animated BPMN symbol studies, and restrained block effects.
- The immersive cultivation art direction adds a compressed local ink-wash mountain-and-river vista, bagua mandalas, locally hosted Playwrite VN calligraphic headings, meditation tools, drifting mist, cranes, and flowing-water motion without a runtime CDN dependency.
- Primary interface headings now use a denser scholarly serif treatment while
  Playwrite VN is reserved for decorative calligraphic accents; the home hero,
  supporting copy, statistics, and BPMN scroll use a more balanced responsive
  typographic scale for long Vietnamese text.
- Six XP-derived academic levels remain authoritative while a separate mastery-gated cultivation journey presents Khai Mạch through Hóa Thần.
- The twelve-module learning map is a responsive mountain-path journey with
  sealed, available, and mastered regions plus keyboard-accessible actions.
- Cultivation is now a separate competency-gated projection: an explicit
  breakthrough requires both the configured XP threshold and authoritative
  mastery of the required lesson and quiz regions.
- The map explains every unmet gate and recommends the next source-authored
  lesson without letting browser state submit or award progress.
- Generated Web Audio river, wind, drone, bell ambience and interface cues require explicit opt-in, remain off by default, and retain an accessible state label on narrow screens.
- Experience settings now provide separate ambience/effect levels, semantic
  token cues for wait/incident/end states, and a device-local low-effects mode
  that stops decorative movement and timed trace playback.
- A bilingual, route-aware academy tour now introduces the shared shell and
  each page's primary activity through a dimmed background, gold spotlight,
  animated calligraphic pointer, step progress, and device-local first-run
  memory. It remains replayable from the header and supports keyboard focus,
  Escape/arrow navigation, reduced motion, and low-effects mode.
- The shared shell now presents nine bilingual, academy-authored Đạo ngôn,
  a manual reflection control, Tao-inspired navigation language, and a
  fine-pointer brush cursor that yields to native touch/text input and turns
  off under low-effects mode.
- Opt-in local ambience now adds sparse original pentatonic flute phrases and
  temple resonance to the existing river, wind, drone, and bell synthesis;
  no referenced YouTube audio or external media is loaded.
- The twelve-region learning map is now an original xianxia adventure atlas
  with an authoritative journey HUD, overall exploration percentage, current
  position beacon, serpentine route, state legend, and accessible locate
  control while preserving every prerequisite and backend unlock rule.
- Dashboard quests, badge descriptions, navigation actions, module names, and BPMN trainer semantics have Vietnamese presentation copy.
- Simulation Playground contains an accessible eight-element BPMN semantic trainer.
- The guided BPMN Workshop builds a bounded single-pool process blueprint with
  accessible node/flow controls and deterministic backend checks for events,
  tasks, gateways, connections, and token reachability.
- Limited recursive-descent Unified EL/JUEL-style and FEEL condition evaluators reject unsupported syntax and code access.
- Bounded DMN tables support FIRST, UNIQUE, and COLLECT with a documented unary-test subset.
- Fixed Smart Lab token simulation covers approval, rejection, timeout, and technical incident paths without an engine instance.
- The Smart Lab Diễn Pháp Đài presents the backend trace with step, play,
  pause, replay, arrow-key navigation, localized node states, and distinct wait,
  gateway, end, and incident treatments.
- Incident scenarios distinguish technical incidents from modeled business outcomes.
- Smart Lab Purchase Approval has eight bounded milestone schemas totaling 100 rubric points.
- Capstone scoring is deterministic and upserts normalized current submissions with weighted feedback.
- Mandatory checks and the 80-point threshold jointly gate completion.
- Capstone completion awards 1000 XP and the Final Project Finisher badge once.
- The capstone workspace supports example-based JSON submission and accessible overall validation.
- Ten private-answer final-assessment questions are backend-scored into immutable attempt history.
- Weighted eligibility policy v2 enforces required lessons, quiz average, all
  14 mentor-reviewed practice stages, final assessment, capstone, and the
  documented 80% total gate. Weights are quiz 30%, practice 25%, boss 15%,
  final assessment 10%, and Smart Lab capstone 20%.
- Idempotent local certificate issuance snapshots the learner result and unlocks the Camunda Quest Graduate badge.
- ReportLab generates a contained one-page PDF with Unicode learner names, a QR verification link, and the required independent-course disclaimer.
- SHA-256 HMAC verification reports valid, revoked, invalid, and missing records without persisting or exposing the configured secret.
- The certificate PDF passed rendered visual inspection for typography, clipping, QR clarity, Vietnamese names, and disclaimer legibility.
- The optional Camunda 7 REST adapter is disabled by default and exposes explicit disabled, connected, and error health states.
- Live deployment validates bounded BPMN XML before constructing Camunda-compatible multipart data.
- Process start, message correlation, and external-task lifecycle calls map bounded typed-scalar payloads to configured `engine-rest` resources.
- Fixed outbound paths, redirect rejection, response/timeout limits, and sanitized failures prevent fake success and credential leakage.
- The playground displays the real optional-adapter state while keeping Simulation available.
- The validated curriculum now contains 12 modules, 45 lessons, 120 quiz
  questions, 15 optional labs, and a 14-stage practice track through Camunda 7
  production thinking.
- Twelve new structured labs use allow-listed backend validators and reproducible smoke-test examples.
- Three private-answer boss challenges persist immutable attempts, award 300 XP once, and provide an authoritative 15% weighted score.
- A perfect learner can now reach a 100 `Outstanding` final score; no missing component is auto-credited.
- Page smoke checks cover the semantic shell, live regions, keyboard focus CSS, reduced motion, and broken routes.
- A protected local admin dashboard presents aggregate user statistics, recent
  activity, and a deterministic backend-derived XP leaderboard.
- The admin account owns a normal learner profile and may open every curriculum
  region, while its completion, XP, scores, and mastery remain evidence-based.
- Learners can submit bounded summaries and up to ten HTTPS evidence references
  for each of 14 ordered practice stages. Only an authenticated admin can set a
  score, request changes, pass a stage, and trigger the idempotent 100 XP award;
  full-track completion adds 300 XP once.
- The dashboard shows reviewed practice progress and the admin dashboard links
  to a server-rendered review queue with submitted, changes-requested, passed,
  and average-score statistics.
- Certificate snapshots include an assessment policy version. An additive
  SQLite migration labels historical rows `v1-legacy-lab`, preserves their old
  HMAC payload, and issues new rows under `v2-practice-2026-07-20`.
- `/projects/ocr-bank-card-opening` presents the OCR bank-card-opening workflow,
  architecture boundary, milestones, acceptance criteria, and ten-case test
  matrix from validated local content. It has no OCR worker, model dependency,
  upload, database table, external health probe, XP, or fake repository/demo link.
- The OCR infographic is served as a local 128 KB WebP asset; repository and demo
  actions appear only after a public HTTPS URL is configured.

## Milestone status

- Milestones 0–18 and the bounded post-MVP Practice/Quiz/Showcase release are complete.
- Milestone 19 remains a separately scoped guarded Live Camunda practice
  candidate.

## Not implemented

- No planned core MVP scope remains unimplemented.
- Spaced-repetition review scheduling, learner export/import, self-service
  password recovery, and advanced cohort filtering are not yet implemented;
  they remain separate post-MVP candidates.

## Known blockers

None.

## Next verified milestone

Milestone 19 — guarded optional Live Camunda 7 practice bridge.

Acceptance:

- Preserve Simulation Mode as the default.
- Require explicit configuration and keep every live action visibly separate
  from the complete default Simulation Mode path.

## Latest validation

- `python -m ruff check .`: passed.
- `python -m mypy app`: passed for 122 source files.
- `python -m pytest`: 78 passed (18 existing HTTPX cookie deprecation warnings).
- `python -m app.scripts.validate_content`: canonical content and complete
  Vietnamese locale coverage, 14-stage practice content, and OCR project
  showcase passed.
- `python -m app.scripts.smoke_test`: complete local course-to-certificate
  journey passed with Practice review, assessment v2, showcase rendering, and
  the optional Live Camunda adapter disabled.
- Browser closeout QA passed at desktop and 390px-class narrow viewport with no
  horizontal overflow, visible keyboard focus, bilingual locale switching, and
  explicit reduced-motion coverage.
