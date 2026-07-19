# Commands

Activate `.venv` before every command.

## Start application

Working directory: repository root

```bash
python -m uvicorn app.main:app
```

## Initialize database

```bash
python -m app.scripts.init_db
```

## Seed content

```bash
python -m app.seed.load
```

Regenerate the reviewed complete Vietnamese translation pack after an intended
canonical curriculum change:

```bash
python -m app.scripts.seed_vi_curriculum
```

Always review the generated diff and run content validation before accepting
it; the generator never changes canonical IDs or scoring data.

## Validate content

```bash
python -m app.scripts.validate_content
```

## Run targeted tests

```bash
python -m pytest tests/test_quizzes.py
```

## Run all tests

```bash
python -m pytest
```

## Lint

```bash
python -m ruff check .
```

## Type check

```bash
python -m mypy app
```

## Smoke test

```bash
python -m app.scripts.smoke_test
```

## Full validation

```bash
python -m ruff check .
python -m mypy app
python -m pytest
python -m app.scripts.validate_content
python -m app.scripts.smoke_test
```

## Reset local runtime data

```bash
python -m app.scripts.reset_local
```
