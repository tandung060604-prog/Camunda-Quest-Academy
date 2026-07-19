# Camunda Assets and Integration Instructions

Applies to `camunda/` and `app/integrations/camunda/`.

## Default behavior

The learning website must run without Camunda installed.

Simulation Mode:

- Uses local Python logic.
- Demonstrates token movement, variables, gateway routing, timers, and errors.
- Must be labeled as simulation.

Live Camunda 7 Mode:

- Optional.
- Disabled by default.
- Uses environment configuration.
- Must fail gracefully.
- Must never start or install Camunda automatically.

## Conventions

- Process-definition keys: kebab-case.
- BPMN element IDs: stable snake_case identifiers.
- External-task topics: kebab-case.
- Message names: kebab-case.
- Business keys and correlation variables: explicit and documented.
- REST variables: JSON-compatible values with explicit Camunda 7 type metadata when needed.
- Do not store credentials in BPMN assets.

## Required warnings

When Live Camunda 7 is not configured, show:

- Simulation remains available.
- No connection was made.
- Setup documentation path.
- No fake deployment success.

## Validation

Check:

- Asset file size limits.
- XML parsing safety.
- Required identifiers.
- Duplicate process IDs.
- Unsupported simulation elements.
