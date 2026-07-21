# System Overview

## Architecture style

A lightweight modular monolith.

```text
Browser
  │
  ├── Server-rendered HTML
  ├── Vanilla JavaScript requests
  ├── Signed HTTP-only local session
  ▼
FastAPI
  ├── Web routes
  ├── JSON API routes
  ├── Domain services
  ├── Simulation engine
  ├── Certificate generator
  └── Optional Camunda 7 REST adapter
  ▼
SQLite + local content files
```

## Why a modular monolith

- Lowest local resource usage.
- One process to start.
- No container requirement.
- No message broker.
- Easy debugging for a beginner.
- Clear future migration boundaries.

## Runtime directories

```text
var/
├── app.db
├── certificates/
├── uploads/
└── logs/
```

## Data ownership

- SQLite: profiles, attempts, lesson/practice progress, XP, badges, capstone, certificates.
- SQLite: local accounts, password hashes, roles, and login timestamps.
- Content files: lessons, quiz definitions, optional lab definitions, glossary,
  the 14-stage practice track, and content-only project showcases.
- Environment: optional integration configuration and certificate secret.

## Failure behavior

- Missing Camunda 7 REST configuration does not block learning.
- Invalid content prevents seed/import and returns a readable report.
- Certificate generation errors do not mark the certificate as issued.
- Database writes use transactions.
- Project showcases never trigger outbound requests, OCR execution, workers, or uploads.
- Registration writes the account, learner profile, initial statistics, and
  creation event atomically. Invalid or expired session cookies are treated as
  signed-out state.
