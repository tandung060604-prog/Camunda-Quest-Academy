"""SQLAlchemy engine, session, and SQLite lifecycle helpers."""

from collections.abc import Generator, Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, event, inspect, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base shared by all application models."""


def _enable_sqlite_foreign_keys(
    dbapi_connection: Any,
    _connection_record: Any,
) -> None:
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


class Database:
    """Own one SQLite engine and its session factory."""

    def __init__(self, path: Path) -> None:
        self.path = path.resolve()
        self.engine: Engine = create_engine(
            URL.create("sqlite+pysqlite", database=str(self.path)),
            connect_args={"check_same_thread": False},
        )
        event.listen(self.engine, "connect", _enable_sqlite_foreign_keys)
        self.session_factory = sessionmaker(
            bind=self.engine,
            class_=Session,
            expire_on_commit=False,
        )

    def create_schema(self) -> None:
        """Create all registered tables after ensuring the runtime directory."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        from app.domains.assessments import models as assessment_models
        from app.domains.auth import models as auth_models
        from app.domains.capstone import models as capstone_models
        from app.domains.certificates import models as certificate_models
        from app.domains.profiles import models as profile_models
        from app.domains.practice import models as practice_models

        _ = (
            assessment_models,
            auth_models,
            capstone_models,
            certificate_models,
            profile_models,
            practice_models,
        )
        Base.metadata.create_all(self.engine)
        self._migrate_legacy_schema()
        from app.domains.gamification.catalog import seed_badges

        with self.session_factory() as session:
            seed_badges(session)

    def _migrate_legacy_schema(self) -> None:
        """Apply small additive SQLite migrations without rewriting user history."""
        inspector = inspect(self.engine)
        if "certificates" not in inspector.get_table_names():
            return
        columns = {item["name"] for item in inspector.get_columns("certificates")}
        if "assessment_policy_version" in columns:
            return
        with self.engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE certificates ADD COLUMN assessment_policy_version "
                    "VARCHAR(40) NOT NULL DEFAULT 'v1-legacy-lab'"
                )
            )

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Yield a session and always close it."""
        with self.session_factory() as session:
            yield session

    def dispose(self) -> None:
        """Release SQLite connections owned by this database."""
        self.engine.dispose()


@lru_cache
def get_database() -> Database:
    """Return the process-wide database configured for this application."""
    return Database(get_settings().database_path)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency providing one session per request."""
    with get_database().session_factory() as session:
        yield session
