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


@pytest.fixture(scope="session")
def account_identity():
    """Ephemeral signing key; no private key/token is written to evidence."""
    import time
    from types import SimpleNamespace
    from cryptography.hazmat.primitives.asymmetric import rsa
    import jwt
    from travel_concierge_security.identity import AccessTokenVerifier, StaticVerificationKeys, TokenProfile
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    issuer = "https://accounts.example.invalid/realms/synthetic"
    def verifier(trusted_issuer=issuer):
        return AccessTokenVerifier(TokenProfile(trusted_issuer, "synthetic-api", "synthetic-client"),
                                   StaticVerificationKeys({"account-key": key.public_key()}))
    def token(subject="synthetic-account", scopes="account:bootstrap account:read", *, iss=issuer, **changes):
        now = int(time.time())
        claims = dict(iss=iss, sub=subject, aud="synthetic-api", azp="synthetic-client",
                      typ="Bearer", iat=now - 1, exp=now + 180, scope=scopes)
        claims.update(changes)
        return jwt.encode(claims, key, algorithm="RS256", headers={"kid": "account-key"})
    return SimpleNamespace(issuer=issuer, verifier=verifier, token=token)
