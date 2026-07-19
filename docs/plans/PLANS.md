# Execution Plan Rules

Use an execution plan for work affecting three or more domains.

## Required sections

- Goal
- User-visible outcome
- In scope
- Out of scope
- Relevant context
- Dependency impact
- Milestones
- Risks
- Decisions
- Progress
- Final validation
- Documentation updates

## Milestone rules

Each milestone must define:

- exact files or directories;
- implementation outcome;
- acceptance criteria;
- validation commands.

Do not proceed while the current milestone validation fails.

## Context control

List the exact documents and source areas required for each milestone. Do not scan unrelated modules.

## Completion

Move a plan to `docs/plans/completed/` only after:

- acceptance criteria pass;
- validation passes;
- current-state documentation is updated;
- known limitations are recorded.
