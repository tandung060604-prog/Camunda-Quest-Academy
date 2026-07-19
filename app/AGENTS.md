# Application Agent Instructions

Applies to `app/`.

## Architecture

The application is one Python service:

- FastAPI for HTTP and JSON APIs
- Jinja2 for server-rendered pages
- Vanilla JavaScript for progressive interaction
- Plain CSS for styling
- SQLAlchemy with SQLite
- Domain services for business rules

## Boundaries

```text
app/
├── main.py
├── core/
├── domains/
├── web/
├── integrations/
├── scripts/
└── seed/
```

- `web/routes/`: HTML page routes only.
- `api/routes/`: JSON API routes only.
- `domains/`: business rules, repositories, schemas, and services.
- `web/templates/`: presentation only.
- `web/static/`: CSS, JavaScript, icons, and local assets.
- `integrations/camunda/`: optional Camunda 7 REST adapter only.
- `scripts/`: validation, smoke tests, and maintenance.

Route handlers must remain thin. Never calculate scores, XP, unlock rules, or certificate eligibility inside templates or route functions.

## Frontend rules

- No Node.js toolchain.
- No external CDN dependency required for core use.
- Use semantic HTML.
- Use native controls.
- Use CSS custom properties.
- Use progressive enhancement.
- Keep essential behavior usable without animation.
- Do not embed large JSON blobs into HTML when an endpoint is clearer.

## Validation

Run targeted tests first, then:

```bash
python -m ruff check app tests
python -m mypy app
python -m pytest
```
