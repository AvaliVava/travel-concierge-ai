"""Process resources and later request sessions; never connect on import."""
from dataclasses import dataclass

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from travel_concierge_shared.config import Settings


@dataclass(frozen=True)
class DatabaseResources:
    engine: Engine
    session_factory: sessionmaker[Session]

    def close(self) -> None:
        self.engine.dispose()


def create_database_resources(settings: Settings) -> DatabaseResources:
    # SQLAlchemy constructs a lazy engine. No connection or SQL is executed here.
    engine = create_engine(
        settings.database_url.get_secret_value(),
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        pool_pre_ping=True,
        echo=False,
        hide_parameters=True,
        connect_args={
            "connect_timeout": settings.db_connect_timeout,
            "options": f"-c statement_timeout={settings.db_statement_timeout_ms} -c timezone=UTC",
        },
    )
    try:
        return DatabaseResources(
            engine=engine,
            session_factory=sessionmaker(bind=engine, expire_on_commit=False),
        )
    except BaseException:
        engine.dispose()
        raise
