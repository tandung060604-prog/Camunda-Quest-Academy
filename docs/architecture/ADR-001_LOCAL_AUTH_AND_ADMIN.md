# ADR-001 — Local Accounts and Protected Administration

## Status

Accepted on 2026-07-20.

The module-gate portion is superseded by
`docs/decisions/ADR-0004-practice-track-and-project-showcase.md`: labs remain
available as optional exercises, while lessons and quizzes unlock modules.

## Context

Learner progress was persisted under UUID profile routes, but the browser had
no durable way to identify the returning learner. Shared navigation could drop
the learner ID, making a saved profile appear lost. The learning map also hid
the exact learning evidence required to unlock the next module.
The requested local instructor view requires private user statistics and a
leaderboard without turning the application into a cloud or multiplayer
service.

## Decision

- Add a one-to-one local account table linked to learner profiles.
- Derive password hashes with standard-library scrypt and random salts.
- Use bounded HMAC-signed HTTP-only cookies for local browser sessions.
- Keep existing unbound profiles readable for local backward compatibility;
  all new web onboarding creates an account and profile atomically.
- Give administrators a linked learner profile. Their role bypasses curriculum
  availability locks so they may study any lesson, but it does not create
  progress, scores, XP, badges, cultivation mastery, or certificate evidence.
- Keep the leaderboard and learner statistics private to the administrator and
  derive them entirely from persisted backend records.
- Project an explicit ordered task checklist and next action for every module.

## Consequences

- Returning learners can recover the same local profile and progress through a
  normal login flow.
- A lost password must currently be rotated locally by the administrator
  maintenance command; email recovery and cloud identity remain out of scope.
- Deployments beyond a trusted local machine must set a strong auth secret and
  use HTTPS so cookies receive the Secure attribute.
- SQLite remains the only datastore and Simulation Mode remains the default.
