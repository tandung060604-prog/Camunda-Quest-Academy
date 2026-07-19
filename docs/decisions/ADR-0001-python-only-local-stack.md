# ADR-0001: Python-only lightweight local stack

- Status: Accepted
- Date: 2026-07-18

## Context

The learner wants a local website but does not want Docker, global package installation, a Node.js build pipeline, or heavy background infrastructure.

## Decision

Use:

- FastAPI
- Jinja2
- vanilla JavaScript
- plain CSS
- SQLAlchemy
- SQLite
- project-local `.venv`

Simulation Mode is the default. Live Camunda 7 REST integration is optional.

## Alternatives considered

### React plus FastAPI

Rejected for MVP because it requires Node.js dependencies and an additional development server.

### Docker Compose

Rejected because it adds memory, disk, and startup overhead.

### PostgreSQL

Rejected because SQLite is sufficient for a single local learner instance.

### Full local Camunda runtime

Not bundled because it is significantly heavier than the learning website. It remains optional.

## Consequences

Positive:

- low resource use;
- simple setup;
- one application process;
- easier Codex context boundaries.

Tradeoffs:

- less complex frontend tooling;
- no full BPMN Modeler;
- limited simulation of Unified EL/JUEL and DMN FEEL;
- live Camunda 7 requires separate manual setup.
