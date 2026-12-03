import pytest
from pydantic import ValidationError

from travel_concierge_api.main import create_app
from travel_concierge_shared.config import Settings
from travel_concierge_shared.exceptions import ConfigurationError

pytestmark = pytest.mark.unit


def test_configuration_is_required_and_factory_sanitizes_failure():
    with pytest.raises(ConfigurationError, match="Invalid local API configuration"):
        create_app()


@pytest.mark.parametrize("changes", [
    {"drivername": "postgresql"}, {"drivername": "postgresql+asyncpg"},
    {"host": "example.invalid"}, {"host": None}, {"host": "127.0.0.2"},
    {"database": None}, {"database": ""}, {"username": None}, {"password": None},
    {"port": 0}, {"port": 65536},
    {"query": {"host": "example.invalid"}}, {"query": {"service": "external"}},
])
def test_rejects_incomplete_nonlocal_and_overridden_dsns(dsn_factory, changes):
    value = dsn_factory(**changes)
    with pytest.raises(ValidationError) as error:
        Settings(database_url=value)
    assert value not in str(error.value)


@pytest.mark.parametrize("value", ["", "not-a-dsn", "sqlite://", "postgresql+psycopg://"])
def test_rejects_malformed_dsns(value):
    with pytest.raises(ValidationError):
        Settings(database_url=value)


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1", "::1"])
def test_accepts_explicit_loopback_hosts(dsn_factory, host):
    assert Settings(database_url=dsn_factory(host=host)).app_env == "local"


@pytest.mark.parametrize("field,value", [
    ("app_env", "production"), ("db_pool_size", 0), ("db_pool_size", -1),
    ("db_max_overflow", 1), ("db_pool_timeout", 0),
    ("db_connect_timeout", -1), ("db_statement_timeout_ms", 0),
])
def test_rejects_invalid_mode_and_limits(dsn_factory, field, value):
    with pytest.raises(ValidationError):
        Settings(database_url=dsn_factory(), **{field: value})


def test_settings_are_redacted_and_injected_settings_are_revalidated(settings):
    assert settings.database_url.get_secret_value() not in repr(settings)
    assert settings.database_url.get_secret_value() not in settings.model_dump_json()
    invalid = settings.model_copy(update={"app_env": "production"})
    with pytest.raises(ConfigurationError):
        create_app(invalid)


def test_env_file_is_explicit_and_process_environment_wins(tmp_path, monkeypatch, dsn_factory):
    file_value = dsn_factory()
    process_value = dsn_factory()
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=" + file_value + "\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ConfigurationError):
        create_app()
    assert create_app(env_file=env_file).state.settings.database_url.get_secret_value() == file_value
    monkeypatch.setenv("DATABASE_URL", process_value)
    assert create_app(env_file=env_file).state.settings.database_url.get_secret_value() == process_value


def test_environment_errors_never_reveal_values(monkeypatch):
    sentinel = "private-configuration-sentinel"
    monkeypatch.setenv("DATABASE_URL", sentinel)
    with pytest.raises(ConfigurationError) as error:
        create_app()
    assert sentinel not in str(error.value)


def test_settings_and_env_file_cannot_be_combined(settings, tmp_path):
    with pytest.raises(ConfigurationError):
        create_app(settings, env_file=tmp_path / ".env")
