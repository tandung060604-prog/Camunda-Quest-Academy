"""Local-first application settings with no external configuration package."""

from dataclasses import dataclass
from functools import lru_cache
from os import environ, getenv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_PREFIX = "CAMUNDA_QUEST_"
_TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
_FALSE_VALUES = frozenset({"0", "false", "no", "off"})


def _strip_optional_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def _load_environment_file(path: Path) -> None:
    """Load project settings from a simple KEY=VALUE file without evaluation."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        key, separator, value = stripped.partition("=")
        key = key.strip()
        if separator and key.startswith(_ENV_PREFIX):
            environ.setdefault(key, _strip_optional_quotes(value.strip()))


def _read_bool(name: str, default: bool) -> bool:
    raw_value = getenv(name)
    if raw_value is None:
        return default
    normalized = raw_value.strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ValueError(f"{name} must be a boolean value, received {raw_value!r}")


def _read_project_path(name: str, default: str) -> Path:
    configured_path = Path(getenv(name, default)).expanduser()
    if configured_path.is_absolute():
        return configured_path
    return (PROJECT_ROOT / configured_path).resolve()


def _read_float(name: str, default: float) -> float:
    raw_value = getenv(name)
    if raw_value is None:
        return default
    try:
        value = float(raw_value)
    except ValueError as error:
        raise ValueError(f"{name} must be a number") from error
    if not 0.1 <= value <= 30:
        raise ValueError(f"{name} must be between 0.1 and 30 seconds")
    return value


def _read_positive_int(name: str, default: int) -> int:
    raw_value = getenv(name)
    if raw_value is None:
        return default
    try:
        value = int(raw_value)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer") from error
    if value <= 0:
        raise ValueError(f"{name} must be positive")
    return value


@dataclass(frozen=True, slots=True)
class Settings:
    """Validated local application settings."""

    app_name: str
    environment: str
    database_path: Path
    simulation_mode: bool
    certificate_secret: str
    certificate_base_url: str
    certificate_dir: Path
    auth_secret: str
    auth_session_hours: int
    camunda_7_enabled: bool
    camunda_7_rest_url: str
    camunda_7_auth_mode: str
    camunda_7_username: str
    camunda_7_password: str
    camunda_7_timeout_seconds: float

    @property
    def operating_mode(self) -> str:
        if self.simulation_mode:
            return "simulation"
        return "disabled"


@lru_cache
def get_settings() -> Settings:
    """Return settings loaded once for the lifetime of the process."""
    _load_environment_file(PROJECT_ROOT / ".env")
    return Settings(
        app_name=getenv("CAMUNDA_QUEST_APP_NAME", "Camunda Quest Academy"),
        environment=getenv("CAMUNDA_QUEST_ENVIRONMENT", "development"),
        database_path=_read_project_path("CAMUNDA_QUEST_DATABASE_PATH", "var/app.db"),
        simulation_mode=_read_bool("CAMUNDA_QUEST_SIMULATION_MODE", True),
        certificate_secret=getenv(
            "CAMUNDA_QUEST_CERTIFICATE_SECRET",
            "local-development-only-change-this-secret",
        ),
        certificate_base_url=getenv(
            "CAMUNDA_QUEST_CERTIFICATE_BASE_URL", "http://127.0.0.1:8000"
        ).rstrip("/"),
        certificate_dir=_read_project_path(
            "CAMUNDA_QUEST_CERTIFICATE_DIR", "var/certificates"
        ),
        auth_secret=getenv(
            "CAMUNDA_QUEST_AUTH_SECRET",
            "local-auth-development-only-change-this-secret",
        ),
        auth_session_hours=_read_positive_int(
            "CAMUNDA_QUEST_AUTH_SESSION_HOURS", 24
        ),
        camunda_7_enabled=_read_bool("CAMUNDA_QUEST_CAMUNDA_7_ENABLED", False),
        camunda_7_rest_url=getenv("CAMUNDA_QUEST_CAMUNDA_7_REST_URL", "").rstrip("/"),
        camunda_7_auth_mode=getenv("CAMUNDA_QUEST_CAMUNDA_7_AUTH_MODE", "none").lower(),
        camunda_7_username=getenv("CAMUNDA_QUEST_CAMUNDA_7_USERNAME", ""),
        camunda_7_password=getenv("CAMUNDA_QUEST_CAMUNDA_7_PASSWORD", ""),
        camunda_7_timeout_seconds=_read_float(
            "CAMUNDA_QUEST_CAMUNDA_7_TIMEOUT_SECONDS", 5.0
        ),
    )
