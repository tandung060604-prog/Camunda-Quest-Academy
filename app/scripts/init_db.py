"""Initialize the configured local SQLite schema."""

from app.core.database import get_database


def main() -> int:
    database = get_database()
    database.create_schema()
    print(f"Database schema ready: {database.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
