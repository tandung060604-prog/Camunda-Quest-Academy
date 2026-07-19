# Skill: Implement a scoped feature

## Use when

A requested feature changes application behavior.

## Workflow

1. Read root and nearest nested `AGENTS.md`.
2. Read `CONTEXT_INDEX.md`.
3. Identify one affected domain.
4. Search existing routes, services, templates, tests, and documentation.
5. Define behavior and acceptance criteria.
6. Implement the smallest complete vertical slice.
7. Run targeted tests.
8. Run lint for changed areas.
9. Update source-of-truth documentation only if behavior or contracts changed.
10. Report changed files, validation, and limitations.

## Do not

- perform unrelated refactors;
- create a second helper before searching;
- add a package without justification;
- scan all content modules for a single feature;
- declare completion with failing tests.
