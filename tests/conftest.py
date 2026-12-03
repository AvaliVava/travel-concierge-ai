"""Offline fixtures: local synthetic settings and an explicit network prohibition."""
import secrets
import socket
import threading
from unittest.mock import Mock

import pytest
from sqlalchemy.engine import URL

from travel_concierge_database.session import DatabaseResources
from travel_concierge_shared.config import Settings


@pytest.fixture(autouse=True)
def offline_environment(monkeypatch, request):
    # Live tests are opt-in by their explicit directory/markers, never by a URL's presence.
    if request.node.get_closest_marker("integration") or request.node.get_closest_marker("migration"):
        return
    for key in (
        "APP_ENV", "DATABASE_URL", "DB_POOL_SIZE", "DB_MAX_OVERFLOW",
        "DB_POOL_TIMEOUT", "DB_CONNECT_TIMEOUT", "DB_STATEMENT_TIMEOUT_MS",
    ):
        monkeypatch.delenv(key, raising=False)

    def deny_network(*args, **kwargs):
        raise AssertionError("Offline test attempted network activity.")

    original_pair = socket.socketpair
    original_connect = socket.socket.connect
    local_state = threading.local()

    def internal_socketpair(*args, **kwargs):
        # Python 3.11 on Windows uses a loopback pair for its event-loop wakeup.
        # Permit only that stdlib operation, never ordinary application connects.
        local_state.creating_pair = True
        try:
            return original_pair(*args, **kwargs)
        finally:
            local_state.creating_pair = False

    def guarded_connect(sock, address):
        if getattr(local_state, "creating_pair", False):
            return original_connect(sock, address)
        return deny_network(sock, address)

    monkeypatch.setattr(socket, "socketpair", internal_socketpair)
    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    monkeypatch.setattr(socket.socket, "connect_ex", deny_network)
    monkeypatch.setattr(socket, "getaddrinfo", deny_network)


@pytest.fixture
def dsn_factory():
    def make(**changes):
        values = dict(
            drivername="postgresql+psycopg", username="local_test",
            password=secrets.token_urlsafe(24), host="127.0.0.1",
            port=5432, database="travel_concierge_test",
        )
        values.update(changes)
        return URL.create(**values).render_as_string(hide_password=False)
    return make


@pytest.fixture
def settings(dsn_factory):
    return Settings(app_env="test", database_url=dsn_factory())


@pytest.fixture
def resources():
    return DatabaseResources(engine=Mock(), session_factory=Mock())
