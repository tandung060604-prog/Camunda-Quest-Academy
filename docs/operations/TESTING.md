# Testing Strategy

## Unit tests

Cover pure rules:

- quiz scoring;
- XP calculation;
- level thresholds;
- badge unlocks;
- streak calculation;
- assessment weighting;
- certificate eligibility;
- verification hash;
- simulation routing.

## Integration tests

Cover:

- profile creation;
- learner registration, logout/login continuity, and profile editing;
- tampered session rejection and role-gated administrator access;
- lesson completion;
- quiz submission;
- lab submission;
- progress aggregation;
- per-region requirement checklists and next-region continuation;
- administrator statistics and deterministic leaderboard ordering;
- capstone milestone update;
- certificate issue transaction;
- certificate verification;
- disabled Camunda adapter.

## Page smoke tests

Using an in-process HTTPX ASGI client:

- home;
- onboarding;
- dashboard;
- map;
- lesson;
- quiz;
- lab;
- capstone;
- certificate;
- verify.

## Content validation

Check:

- unique IDs;
- valid references;
- required headings;
- score ranges;
- no leaked answers in public payload;
- valid prerequisite graph;
- valid XP values.

## Performance target

On a normal laptop:

- application starts as one Python process;
- dashboard HTML endpoint is responsive with seeded local data;
- no external network request is required for core pages.
