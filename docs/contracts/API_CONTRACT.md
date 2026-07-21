# API Contract

Prefix: `/api`

## Health

### GET `/health`

Returns local application status. Milestone 0 defaults to:

```json
{
  "status": "ok",
  "mode": "simulation"
}
```

The bootstrap health endpoint does not probe or claim a live Camunda connection.

### GET `/camunda/health`

Returns disabled, connected, or error for the configured Camunda 7 REST engine.
The response always reports whether a connection was made, confirms that
Simulation remains available, and points to `docs/operations/LOCAL_SETUP.md`.
Disabled and connection-error states never claim a deployment or engine success.

## Local authentication

The server-rendered local account routes are:

- GET/POST `/login`
- POST `/logout`
- GET/POST `/account/profile`
- GET/POST `/onboarding` for atomic learner-account registration

Passwords are accepted only for registration, login, and the local
administrator maintenance command. They are never returned by HTML or JSON
responses. Successful registration and login set a bounded, HMAC-signed,
HTTP-only, SameSite=Lax cookie. Tampered or expired cookies are treated as
signed out. Account-bound learner pages require the matching learner session;
an administrator may inspect other local learner pages.

## Administration

- GET `/api/admin/overview`
- GET `/admin`

Both require an authenticated `admin` role. The overview returns aggregate
profile/account counts, XP, completed lessons and modules, quiz/lab attempts
and pass rates, practice submissions by status, practice average score, issued
certificate count, recent activity, and a deterministic
XP leaderboard. Ranking order is total XP descending, mastered regions
descending, normalized display name, then learner ID. Non-admin requests return
`admin_required`; signed-out JSON requests return `authentication_required`.

## Profiles

### POST `/profiles`

Creates a learner and its initial stats atomically. Returns `201`.

```json
{
  "display_name": "Lan Anh",
  "email": "lan@example.com",
  "avatar": "process-explorer"
}
```

`email` is optional. Supported avatars are `process-explorer`, `bpmn-apprentice`, and `workflow-builder`.

### GET `/profiles/{learner_id}`

Returns the local learner profile or `profile_not_found`.

### PATCH `/profiles/{learner_id}`

Updates one or more of `display_name`, `email`, and `avatar`. Sending `email: null` clears the optional email.

## Curriculum

- GET `/modules`
- GET `/modules/{module_slug}`
- GET `/lessons/{lesson_slug}`

These endpoints, plus public quiz and lab GET endpoints, accept
`?locale=en|vi`. API responses default to canonical English when omitted.
Locale selection changes presentation fields only; IDs, prerequisites, scores,
XP, and private-field boundaries do not change.

## Progress

- GET `/learners/{learner_id}/progress`
- POST `/learners/{learner_id}/lessons/{lesson_id}/complete`

Progress includes every seeded lesson plus learner-aware module completion,
percentage, lock reason, and next accessible lesson. Lesson completion is
idempotent and returns newly awarded XP, total XP, current level, and newly
unlocked badges. Locked content returns `content_locked` with HTTP 409.

Each module progress item also includes ordered `tasks` for every required
lesson and linked quiz. Optional labs remain available outside the module gate.
Each task has a backend-derived completed
flag and action URL. `completed_parts`, `total_parts`, `quiz_count`, `lab_count`,
`next_action_url`, and `next_action_label` make the complete gate and the next
newly available region explicit. Administrator-linked learners receive unlocked
content availability but no synthetic task completion.

## Quizzes

- GET `/quizzes/{quiz_id}`
- POST `/quizzes/{quiz_id}/attempts`
- GET `/learners/{learner_id}/quizzes/{quiz_id}/attempts`

The curriculum GET response must not include correct answers, explanations, or
private feedback. Public questions include the canonical `category` used to
audit the 3 foundation / 5 scenario / 2 debugging mix. Submit all question IDs
in one backend-scored request:

```json
{
  "learner_id": "learner-uuid",
  "answers": {"question-00-01-01": "b"}
}
```

The response includes immutable attempt number, score, pass state, staged
per-question feedback, newly awarded XP, and separate best score. A wrong
answer reveals misconception, conceptual hint, similar example, then full
solution over attempts 1–4. Correct question XP is awarded once.

Quiz attempt submission accepts `?locale=en|vi`; scoring always uses canonical
question and option IDs, while newly returned staged feedback uses the requested
locale.

## Labs

- GET `/labs/{lab_id}`
- POST `/labs/{lab_id}/attempts`
- POST `/labs/{lab_id}/hints`
- GET `/learners/{learner_id}/labs/{lab_id}/attempts`

Lab attempts use `{ "learner_id": "...", "submission": { ... } }`. Validation
profiles are allow-listed Python functions and are never returned publicly.
Hint requests use `{ "learner_id": "..." }`, progress through four stages, and
remove only the no-hint bonus. Passing lab and bonus XP use unique award keys.

Labs are optional practice. Their routes, attempt history, hints, and earned XP
remain supported, but a lab is not a module-completion or certificate gate.

Lab attempt and hint POST endpoints accept `?locale=en|vi`; only their readable
check and hint messages are localized.

## 14-day practice track

- GET `/practice-tracks/camunda-7-14-day`
- GET `/learners/{learner_id}/practice-tracks/camunda-7-14-day`
- POST `/learners/{learner_id}/practice-tracks/camunda-7-14-day/days/{day_id}/submit`
- POST `/admin/practice-submissions/{submission_id}/review`

The public track response contains the 14 ordered day definitions and no learner
state. The learner response adds backend-derived status, score, prerequisite
state, progress totals, and next action. A submission uses bounded text and
reference-only evidence:

```json
{
  "summary": "Modeled and deployed the Day 2 workflow.",
  "evidence_references": [
    {"label": "Commit", "url": "https://github.com/example/repo/commit/abc"}
  ]
}
```

The backend accepts at most ten HTTPS evidence references and never accepts a
binary upload or local filesystem path. Day prerequisites are enforced. A learner
cannot submit `status`, `score`, reviewer fields, or XP.

The admin review body is `{ "decision": "passed|changes_requested", "score":
80, "feedback": "..." }`. Only an authenticated administrator may review.
`passed` requires a score of at least 80, awards 100 XP once for the day, and
awards a separate 300 XP once when all 14 days have passed.

## Gamification

- GET `/learners/{learner_id}/gamification`
- POST `/learners/{learner_id}/cultivation/breakthrough`
- GET `/learners/{learner_id}/quests`
- GET `/badges`

Gamification returns configured level details, XP to next level, streak,
earned/all badges, and `sound_enabled: false`. Quests are derived from the
current UTC+7 learning day. The frontend never submits XP, level, badge, quest,
streak, completion, or unlock totals.

Gamification also returns a separate cultivation projection containing the
confirmed realm, next-realm requirements, gate progress, readiness flags, and a
server-selected next action. Breakthrough accepts no client progress payload;
it records the next realm only when both its XP threshold and module-mastery
requirements are already authoritative. An unmet gate returns
`cultivation_gate_not_ready` with HTTP 409.

The response includes six scholarly artifacts with bilingual presentation
fields, a decorative symbol, source badge slug, and derived unlock state.
Artifacts are read-only projections of earned badges and have no independent
inventory or scoring authority.

## Simulation playground

- GET `/simulation/bpmn/elements`
- POST `/simulation/bpmn/workshop/validate`
- POST `/simulation/expressions/juel`
- POST `/simulation/expressions/feel`
- POST `/simulation/dmn/evaluate`
- POST `/simulation/workflow/run`
- POST `/simulation/incidents/run`

Every successful response includes `mode: "simulation"`. Expression requests
use `{ "expression": "...", "variables": { ... } }` with scalar variables
only. DMN accepts at most 50 bounded rules and FIRST, UNIQUE, or COLLECT.
Workflow simulation accepts the fixed Smart Lab scenario fields and always
returns `engine_instance_id: null`. Unsupported syntax and ambiguous UNIQUE
tables return `invalid_simulation_input`; no request is evaluated as code.

The BPMN Workshop validator accepts a bounded single-pool blueprint with 2–14
nodes and 1–28 Sequence Flows. Supported node types are Start Event, End Event,
User Task, Service Task, Exclusive Gateway, Parallel Gateway, and Message Catch
Event. The response contains stable checks for boundaries, activity presence,
connections, gateway branches, and reachability plus a presentation score. It
always returns `engine_instance_id: null`; it does not accept BPMN XML, execute
a process, or deploy to Camunda 7.

## Capstone

- GET `/learners/{learner_id}/capstone`
- POST `/learners/{learner_id}/capstone/{milestone}/submit`
- POST `/learners/{learner_id}/capstone/validate`

The GET response exposes eight stable rubric sections totaling 100 points,
current normalized submissions, weighted check feedback, example payloads,
mandatory state, and overall score. Submit one bounded JSON object as:

```json
{
  "submission": {"trigger": "Requester submits a purchase request"}
}
```

Each milestone has a distinct schema and rejects missing, extra, oversized, or
invalid fields with `invalid_capstone_submission`. Submissions upsert the
current deterministic result. Validation requires all eight records, every
mandatory check, and at least 80 points; successful validation awards 1000 XP
and the final-project badge once.

## Assessment

- GET `/learners/{learner_id}/assessment`
- POST `/learners/{learner_id}/assessment/submit`

The GET response returns ten public questions without correct answers or
explanations, immutable attempt summaries, weighted components, eligibility
requirements, final score, classification, and stable blocker IDs. Submit
exactly one option ID for every question:

```json
{
  "answers": {"final-01": "b", "final-02": "a"}
}
```

The backend scores all ten answers, persists one immutable attempt, and only
then returns per-question correctness, correct answers, explanations, and the
separate best score. Incomplete, extra, or invalid answers return
`invalid_final_assessment_submission` with HTTP 422.

Eligibility requires all required lessons, quiz average of at least 80%, all
14 practice days reviewed as passed, a final-assessment best score of at least 80%, a completed
capstone of at least 80 with mandatory checks, and a weighted total of at least
80. Component weights are quizzes 30%, 14-day practice 25%, boss challenges
15%, final assessment 10%, and capstone 20%. Optional lab results do not affect
eligibility or the weighted score.

## Boss challenges

- GET `/learners/{learner_id}/boss-challenges`
- POST `/learners/{learner_id}/boss-challenges/{challenge_id}/attempts`

Three code-owned five-question scenario challenges expose no correct answers or
explanations before submission. A complete backend-scored submission passes at
80%, persists immutable history, maintains a separate best score, and awards
300 XP once per challenge. The boss component is the average of the three best
scores, with unattempted challenges contributing zero.

## Certificates

- POST `/learners/{learner_id}/certificates`
- GET `/certificates/{certificate_code}`
- GET `/certificates/{certificate_code}/pdf`
- GET `/certificates/{certificate_code}/verify`

Issuance rejects unmet eligibility with `certificate_ineligible` and stable
blocker IDs. A successful request is idempotent for the learner and returns the
immutable certificate snapshot plus its local verification URL. The PDF is
stored below the configured certificate directory, includes a QR verification
link and required independent-course disclaimer, and is available only while
the record remains valid.

Public verification always returns HTTP 200 with one of `valid`, `revoked`,
`invalid`, or `not_found`. `invalid` means the stored canonical fields no longer
match their SHA-256 HMAC. The configured secret is never included in an API
response, template, PDF, log, or database row. Both PDF and verification page
state that the certificate is not an official Camunda certification and is
valid only within this local application instance.

## Project showcase

The server-rendered public route `GET /projects/ocr-bank-card-opening` presents
a validated local, content-only project profile. It may render configured HTTPS
repository and demo links, but the application does not probe those URLs. The
showcase has no JSON mutation API, learner progress, XP, OCR execution, upload,
worker, or project database table.

## Optional Camunda

- POST `/camunda/deployments`
- POST `/camunda/process-instances`
- POST `/camunda/messages`
- POST `/camunda/external-tasks/fetch-and-lock`
- POST `/camunda/external-tasks/{external_task_id}/complete`
- POST `/camunda/external-tasks/{external_task_id}/bpmn-error`
- POST `/camunda/external-tasks/{external_task_id}/failure`

These academy endpoints adapt to Camunda 7 `engine-rest` deployment, process-definition, message, and external-task resources. All optional endpoints return a stable `camunda_disabled` error when integration is disabled.

### Deployment request

`POST /camunda/deployments` accepts one bounded resource and constructs the
Camunda multipart request on the server:

```json
{
  "deployment_name": "academy-purchase-approval",
  "resource_name": "purchase-approval.bpmn",
  "bpmn_xml": "<definitions>...</definitions>",
  "enable_duplicate_filtering": true,
  "deploy_changed_only": true
}
```

DTD/entity declarations, malformed XML, non-BPMN roots, missing/duplicate
process IDs, and non-kebab-case process keys return
`invalid_camunda_resource` before an outbound request is attempted.

### Process and message requests

Process start uses a body-owned `process_definition_key`, optional
`business_key`, and at most 50 typed scalar variables. Message correlation uses
`message_name`, optional business/process-instance correlation, bounded typed
correlation/process variables, and optional `correlate_all`. Each local variable
has `{ "value": ..., "type": "String|Integer|Long|Double|Boolean" }`; `type`
is optional when Camunda can infer a scalar type. Serialized Java Object values
are rejected.

### External-task requests

Fetch-and-lock requires a bounded worker ID, 1–20 tasks, and 1–10 unique
kebab-case topics with lock durations from 1,000 to 600,000 milliseconds.
Complete requires the same worker ID plus optional process/local variables.
BPMN error requires a worker ID and error code. Failure requires a worker ID,
message, non-negative retry count, and retry timeout. These are explicit calls;
the academy does not start a polling worker.

Successful operations return `mode: "live_camunda_7"`, the operation name,
`status: "completed"`, and the bounded decoded Camunda JSON result or `null`
for successful HTTP 204 responses. Configuration, connection, unsupported
response, and upstream HTTP failures use stable errors and never include the
configured URL, Authorization header, credentials, or upstream response body.
