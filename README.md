# Camunda Quest Academy — Codex Project Kit

This repository contains the project memory and bootstrap for a lightweight local Camunda 7.24 LTS learning website.

## Design constraints

- Python-only application runtime
- Project-local `.venv`
- FastAPI + Jinja2 + vanilla JavaScript + CSS
- SQLite
- No Docker
- No Conda
- No Node.js or npm
- No globally installed packages
- Simulation Mode works without Camunda
- Live Camunda 7 REST Mode is optional

## Start here

1. Read `CODEX_START_PROMPT.md`.
2. Open the repository in Codex.
3. Give Codex the prompt from that file.
4. Let Codex follow `AGENTS.md` and `docs/plans/active/MVP_EXECUTION_PLAN.md`.

## Expected future source layout

```text
app/
├── main.py
├── core/
├── domains/
├── web/
│   ├── templates/
│   └── static/
├── integrations/
├── scripts/
└── seed/

content/
├── manifest.yaml
├── modules/
└── glossary/

tests/
var/
```

The `var/` directory stores runtime data and generated certificates and must not be committed.
