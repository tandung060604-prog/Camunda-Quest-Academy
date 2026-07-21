# Assessment Rules

## Weighting

- Quizzes: 30%
- Fourteen-stage practice track: 25%
- Boss challenges: 15%
- Final assessment: 10%
- Capstone: 20%

## Completion requirements

- 100% required lessons completed
- Average quiz score at least 80%
- All fourteen practice stages reviewed and passed at 80% or higher
- Final assessment at least 80%
- Capstone at least 80%
- Final weighted score at least 80%

## Classification

- 80–84: Completed
- 85–89: Proficient
- 90–94: Advanced
- 95–100: Outstanding

## Security and fairness

- Correct answers are not returned before submission.
- Backend calculates all scores.
- Best-score and attempt history are separate concepts.
- Hints may reduce bonus XP but do not block completion.
- A learner cannot obtain a certificate by navigating pages only.
- Practice stage pass state and score are administrator-owned; the learner
  browser can only submit bounded evidence summaries and references.
- Optional labs do not contribute assessment weight or certificate eligibility.

## Capstone rubric

- Process discovery: 10
- BPMN design: 20
- Variables and forms: 10
- Unified EL/JUEL conditions and DMN FEEL: 15
- Service-task and external-task design: 10
- Events and message correlation: 10
- Error handling: 10
- Testing strategy: 10
- Final explanation: 5

## Capstone milestones

The Smart Lab Purchase Approval capstone has eight stable milestones:

1. `01-discovery` — trigger, outcomes, actors, exceptions, and assumptions (10 points).
2. `02-bpmn-design` — process key, participants/lanes, flow nodes, sequence flows, and message flows (20 points).
3. `03-variables-forms` — typed variables, scope, form fields, validation, and required data (10 points).
4. `04-expressions-dmn` — Unified EL/JUEL conditions, DMN rules, FEEL unary tests, hit policy, and null handling (15 points).
5. `05-service-external-tasks` — implementation boundary, topic, fetch-and-lock lifecycle, idempotency, and retries (10 points).
6. `06-events-messages` — message name, business key, correlation variables, timer, and timeout path (10 points).
7. `07-error-handling` — BPMN errors, technical failures, retries, incidents, and recovery responsibility (10 points).
8. `08-testing-explanation` — happy/rejection/timeout/failure tests, observability/versioning, and final explanation (15 points: testing 10 plus explanation 5).

Each milestone has code-owned deterministic checks whose weights sum to its
rubric maximum. Resubmitting the same normalized payload must produce the same
score and feedback. A milestone is `passed` only when all of its mandatory
checks pass. Overall capstone completion requires all eight milestone records,
all mandatory checks, and at least 80/100. Completion awards 1000 XP once.
