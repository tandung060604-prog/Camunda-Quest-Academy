"""Shared isolated database fixtures."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.core.database import Database, get_session
from app.main import app


@pytest.fixture
def database(tmp_path: Path) -> Iterator[Database]:
    test_database = Database(tmp_path / "test.db")
    test_database.create_schema()
    yield test_database
    test_database.dispose()


@pytest.fixture
def test_app(database: Database) -> Iterator[FastAPI]:
    def override_session() -> Iterator[Session]:
        with database.session_factory() as session:
            yield session

    original_database = app.state.database
    app.state.database = database
    app.dependency_overrides[get_session] = override_session
    yield app
    app.dependency_overrides.clear()
    app.state.database = original_database
