# Skill: Release check

## Use when

A milestone or version is about to be declared complete.

## Checks

1. `.venv` is not tracked.
2. `.env` is not tracked.
3. No Docker or Node requirement was added.
4. No secrets are present.
5. No fake buttons or placeholder routes.
6. Public quiz payloads do not expose answers.
7. Certificate eligibility is backend-authoritative.
8. Simulation and live modes are clearly separated.
9. All documented commands are correct.
10. Full validation passes.

## Commands

```bash
python -m ruff check .
python -m mypy app
python -m pytest
python -m app.scripts.validate_content
python -m app.scripts.smoke_test
```
