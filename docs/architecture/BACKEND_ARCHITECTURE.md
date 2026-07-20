# Backend Architecture

## Technology

- FastAPI
- SQLAlchemy
- SQLite
- Pydantic settings
- Jinja2
- ReportLab
- QR code generation

## Domain layout

Each domain may contain:

```text
router.py
schemas.py
models.py
repository.py
service.py
rules.py
```

Use only the files a domain actually needs.

## Rules

- Route handlers validate transport input and call services.
- Services implement business rules.
- Repositories implement persistence.
- Models do not contain unrelated domain logic.
- Scoring and certificate eligibility are pure, testable functions where possible.
- Database transactions must protect multi-step updates.
- Passwords use standard-library `hashlib.scrypt` with a unique random salt;
  plaintext passwords are never persisted or returned.
- Browser sessions are bounded, HMAC-signed, HTTP-only cookies. Account role is
  reloaded from SQLite for each authenticated request.
- Administrator access is role-gated on the backend. The admin curriculum
  bypass affects content availability only; it never fabricates completion,
  scores, XP, badges, or certificate eligibility.
- Administrator statistics and ranking are read-only projections of persisted
  learner records. The browser never submits leaderboard totals.

## Content loading

Content files are validated during seed/import.

The public lesson API must never include:

- correct quiz answers;
- hidden lab validation rules;
- private rubric internals not intended for learners.

## Error format

JSON API errors should use:

```json
{
  "error": {
    "code": "stable_error_code",
    "message": "Human-readable explanation",
    "details": {}
  }
}
```
