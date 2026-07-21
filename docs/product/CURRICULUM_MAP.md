# Curriculum Map

## Platform target

The curriculum targets Camunda 7.24 LTS. Java engine concepts are taught through explanation and simulation; the academy application itself remains Python-only and never installs a Camunda engine.

The canonical English curriculum owns stable module, lesson, quiz-question,
option, and lab IDs. A validated complete Vietnamese presentation pack covers
all teaching prose, quiz feedback paths, lab briefs, and glossary terms without
changing progression or assessment authority.

## Module 0 — Orientation

- Camunda 7 and workflow orchestration
- Camunda 7.24 LTS lifecycle and migration awareness
- Simulation versus live execution
- Process Engine, Tasklist, Cockpit, and Admin overview
- Local learning environment

## Module 1 — Process Foundation

- BPM
- As-Is and To-Be
- Actors
- Happy path and exception path
- Process boundaries

## Module 2 — BPMN Foundation

- Events
- Tasks
- Sequence flow
- Pool and lane
- Subprocess

## Module 3 — Gateways

- Exclusive
- Parallel
- Inclusive
- Event-based
- Deadlock anti-patterns

## Module 4 — Variables and Expressions

- Process variables
- Process and local scope
- Input/output mapping
- Unified EL/JUEL conditions and delegate expressions
- FEEL scope inside DMN
- Null and type handling

## Module 5 — Human Tasks and Forms

- User task
- Assignee, candidate users, and candidate groups
- Tasklist lifecycle: claim, complete, delegate, and resolve
- Generated forms, embedded forms, and Camunda Forms
- Form fields and validation
- Escalation

## Module 6 — Service Tasks and External Tasks

- Java Delegate and delegate-expression concepts
- External task topics
- Fetch-and-lock worker lifecycle
- Complete, BPMN error, failure, retry, and lock extension
- Idempotency
- Lock duration and timeout

## Module 7 — Events and Messages

- Timer
- Message
- Message name, business key, and correlation variables
- Boundary events
- Timeout paths

## Module 8 — Jobs, Errors, and Incidents

- Business error
- Technical error
- BPMN error
- Asynchronous continuations and Job Executor
- Job and external-task retries
- Incident creation and resolution in Cockpit

## Module 9 — DMN

- Inputs and outputs
- Rules
- Hit policies
- FEEL unary tests and expressions
- Business Rule Task integration
- Approval decision table

## Module 10 — Integration

- Camunda 7 `engine-rest` resources and typed variables
- Deployment and process-definition keys
- Start process by definition key
- Correlate message
- External-task fetch-and-lock
- External system mapping
- Basic authentication, timeout, and secret handling

## Module 11 — Testing and Production Thinking

- Happy path
- Rejection path
- Timeout
- Job and external-task failure
- History and Cockpit observability
- Process-definition versioning and migration awareness

## Module 12 — Capstone

Smart Lab Purchase Approval.

## Parallel 14-stage practice track

The evidence-based Camunda 7 practice track is a separate ordered journey that
maps real Modeler, Camunda Run, Tasklist, Cockpit, REST, worker, DMN, testing,
and external-project evidence back to modules 0–11. A stage is not tied to a
calendar deadline. Days 12–14 design, implement, and verify the OCR project in
an external repository; the academy stores only bounded summaries and evidence
references reviewed by a local administrator.

Labs remain available as optional practice and preserve their historical IDs,
attempts, hints, and XP. They are not required for module mastery or certificate
eligibility under assessment policy v2.

## Minimum content target

- 45 lessons
- 120 quiz questions: exactly 10 in each module 0–11
- 15 optional legacy labs
- 14 reviewed practice stages
- 10 badges
- 5 daily quests
- 1 final assessment
- 1 capstone
- 1 content-only external project showcase
