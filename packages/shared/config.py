"""Explicit local/test settings. Importing this module reads no configuration."""
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=None,
        extra="ignore",
        case_sensitive=True,
        populate_by_name=True,
        hide_input_in_errors=True,
        frozen=True,
        revalidate_instances="always",
    )

    app_env: Literal["local", "test"] = Field(default="local", validation_alias="APP_ENV")
    database_url: SecretStr = Field(validation_alias="DATABASE_URL")
    db_pool_size: int = Field(default=2, gt=0, validation_alias="DB_POOL_SIZE")
    db_max_overflow: int = Field(default=0, ge=0, le=0, validation_alias="DB_MAX_OVERFLOW")
    db_pool_timeout: int = Field(default=1, gt=0, validation_alias="DB_POOL_TIMEOUT")
    db_connect_timeout: int = Field(default=2, gt=0, validation_alias="DB_CONNECT_TIMEOUT")
    db_statement_timeout_ms: int = Field(
        default=1000, gt=0, validation_alias="DB_STATEMENT_TIMEOUT_MS"
    )

    @field_validator("database_url")
    @classmethod
    def validate_local_database(cls, value: SecretStr) -> SecretStr:
        try:
            url = make_url(value.get_secret_value())
            valid = (
                url.drivername == "postgresql+psycopg"
                and url.host in {"localhost", "127.0.0.1", "::1"}
                and bool(url.database and url.database.strip())
                and bool(url.username)
                and bool(url.password)
                and (url.port is None or 0 < url.port < 65536)
                and not url.query
            )
        except (ArgumentError, ValueError, TypeError):
            valid = False
        if not valid:
            # Query overrides/service files could bypass the explicit local host.
            raise ValueError("A complete local PostgreSQL/Psycopg DSN without query overrides is required.")
        return value
