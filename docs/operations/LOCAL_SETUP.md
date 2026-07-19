# Local Setup

## Requirements

- Python 3.11 or newer
- Git
- A modern web browser

No Docker, Conda, Node.js, or global Python package installation is required.

## Windows PowerShell

```powershell
.\scripts\setup.ps1
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

## Linux or macOS

```bash
./scripts/setup.sh
.venv/bin/python -m uvicorn app.main:app
```

The setup scripts create the repository-local `.venv`, install dependencies only
inside it, copy `.env.example` to `.env` only when `.env` does not exist, and
initialize the local SQLite schema under `var/`.
The same setup run validates the file-backed curriculum before reporting success.

## Resource-saving defaults

- One Uvicorn process and worker by default.
- SQLite.
- Simulation Mode.
- No background scheduler.
- No Camunda engine.
- No browser automation unless E2E testing is requested.
- Development logs at INFO or WARNING.

## Optional Live Camunda 7 REST adapter

The academy does not download or start Camunda. Simulation remains the complete
default path. To connect an engine you already operate, copy `.env.example` to
the ignored local `.env` file and configure:

```env
CAMUNDA_QUEST_CAMUNDA_7_ENABLED=false
CAMUNDA_QUEST_CAMUNDA_7_REST_URL=http://127.0.0.1:8080/engine-rest
CAMUNDA_QUEST_CAMUNDA_7_AUTH_MODE=none
CAMUNDA_QUEST_CAMUNDA_7_USERNAME=
CAMUNDA_QUEST_CAMUNDA_7_PASSWORD=
CAMUNDA_QUEST_CAMUNDA_7_TIMEOUT_SECONDS=5
```

Use `AUTH_MODE=basic` only when the configured endpoint requires it, then set
both username and password. Keep `.env` local and ignored. The configured URL
must be the REST base URL, not an individual resource URL, and cannot contain
credentials, a query, or a fragment. Enable the adapter only after the URL and
authentication are ready, restart the one Uvicorn process, then inspect:

```text
http://127.0.0.1:8000/api/camunda/health
```

The adapter uses bounded timeouts, rejects redirects, never logs or persists
credentials, and returns a real connection error instead of falling back to a
simulated success. Deployment accepts one bounded BPMN XML resource through the
academy API; DTD and entity declarations are forbidden.
