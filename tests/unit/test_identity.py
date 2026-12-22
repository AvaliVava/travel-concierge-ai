"""Offline signed-token and HTTP authentication contracts; no real OIDC evidence."""
from dataclasses import FrozenInstanceError
from datetime import datetime
import json
import logging
import secrets
import subprocess
import sys
from unittest.mock import Mock

from cryptography.hazmat.primitives.asymmetric import ec, rsa
from fastapi import Depends, HTTPException
from fastapi.testclient import TestClient
import jwt
import pytest

from travel_concierge_api.api.dependencies import (
    AppDependencies, get_verified_principal, require_permission,
)
from travel_concierge_api.main import create_app
from travel_concierge_security.identity import (
    AccessTokenVerifier, BUSINESS_PERMISSIONS, InvalidAccessToken, LOCAL_SCOPES,
    RejectionReason as R, StaticVerificationKeys, TokenProfile,
    VerificationConfigurationError, VerifiedPrincipal,
)

pytestmark = pytest.mark.unit
NOW = 1_800_000_000
ISSUER = "https://identity.example.invalid/realms/synthetic"
AUDIENCE = "synthetic-api"
CLIENT = "synthetic-web"
KID = "synthetic-key-1"
ABSENT = object()


@pytest.fixture(autouse=True)
def controlled_jwt_clock(monkeypatch):
    # PyJWT's standard claim checks stay enabled. Replace only its test clock.
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromtimestamp(NOW, tz=tz)
    monkeypatch.setattr(jwt.api_jwt, "datetime", Clock)


@pytest.fixture(scope="session")
def signing_keys():
    # Generated in memory only. No private PEM, key file or committed fixture.
    return tuple(rsa.generate_private_key(public_exponent=65537, key_size=2048) for _ in range(2))


@pytest.fixture
def profile():
    return TokenProfile(ISSUER, AUDIENCE, CLIENT, clock_allowance_seconds=30)


@pytest.fixture
def resolver(signing_keys):
    return StaticVerificationKeys({KID: signing_keys[0].public_key()})


@pytest.fixture
def verifier(profile, resolver):
    return AccessTokenVerifier(profile, resolver)


@pytest.fixture
def token(signing_keys):
    class AdversarialSigner(jwt.api_jws.PyJWS):
        # Test-only generation of invalid headers. Verification never uses this
        # instance; PyJWT's normal parser and signature/claim checks stay enabled.
        def _validate_headers(self, headers, *, encoding=False):
            if not encoding:
                super()._validate_headers(headers, encoding=encoding)

    def make(changes=None, *, headers=None, key=None, algorithm="RS256"):
        claims = {
            "iss": ISSUER, "aud": AUDIENCE, "sub": "synthetic-subject",
            "iat": NOW - 10, "exp": NOW + 120, "nbf": NOW - 10,
            "typ": "Bearer", "azp": CLIENT, "scope": "openid trips:read",
        }
        for name, value in (changes or {}).items():
            if value is ABSENT:
                claims.pop(name, None)
            else:
                claims[name] = value
        merged_headers = {"kid": KID, **(headers or {})}
        merged_headers = {name: value for name, value in merged_headers.items() if value is not ABSENT}
        return AdversarialSigner().encode(
            json.dumps(claims).encode("utf-8"), signing_keys[0] if key is None else key,
            algorithm=algorithm, headers=merged_headers,
        )
    return make


@pytest.fixture
def identity_app(settings, resources, verifier):
    app = create_app(settings, dependencies=AppDependencies(
        resource_factory=lambda settings: resources, access_token_verifier=verifier,
    ))

    @app.get("/_test/identity")
    def identity(principal=Depends(get_verified_principal)):
        assert isinstance(principal, VerifiedPrincipal)
        return {"verified": True}

    @app.get("/_test/permitted")
    def permitted(principal=Depends(require_permission("trips:read"))):
        assert principal.has_permission("trips:read")
        return {"permitted": True}

    return app


def assert_error(response, status):
    expected = {401: "authentication_required", 403: "permission_denied", 500: "internal_error"}
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"error", "request_id"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == expected[status]
    assert body["error"]["details"] == []
    assert body["request_id"] == response.headers["x-request-id"]
    if status == 401:
        assert response.headers["www-authenticate"] == "Bearer"
    else:
        assert "www-authenticate" not in response.headers


def test_verified_provider_identity_is_immutable_not_an_account(verifier, token):
    principal = verifier.verify(token())
    assert (principal.issuer, principal.subject, principal.authorized_client) == (
        ISSUER, "synthetic-subject", CLIENT,
    )
    assert principal.audiences == (AUDIENCE,)
    assert principal.scopes == frozenset({"openid", "trips:read"})
    assert (principal.issued_at, principal.expires_at) == (NOW - 10, NOW + 120)
    assert not hasattr(principal, "account_id")
    assert principal.has_permission("trips:read")
    assert not principal.has_permission("openid")
    assert "synthetic-subject" not in repr(principal)
    with pytest.raises(FrozenInstanceError):
        principal.subject = "changed"


@pytest.mark.parametrize("audience", [AUDIENCE, ["another-audience", AUDIENCE]])
def test_keycloak_shaped_string_and_array_audiences(verifier, token, audience):
    assert AUDIENCE in verifier.verify(token({"aud": audience})).audiences


@pytest.mark.parametrize("claim", ["iss", "sub", "aud", "exp", "iat", "typ", "azp"])
def test_required_claim_missing_fails_for_that_contract(verifier, token, identity_app, claim):
    encoded = token({claim: ABSENT})
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(encoded)
    assert failure.value.reason is R.REQUIRED_CLAIM
    with TestClient(identity_app) as client:
        assert_error(client.get("/_test/identity", headers={"Authorization": "Bearer " + encoded}), 401)


BAD_CLAIMS = [
    ("wrong-issuer", {"iss": ISSUER + "/foreign"}, R.ISSUER),
    ("issuer-prefix", {"iss": ISSUER[:-1]}, R.ISSUER),
    ("issuer-type", {"iss": [ISSUER]}, R.ISSUER),
    ("wrong-audience", {"aud": "foreign-api"}, R.AUDIENCE),
    ("audience-substring", {"aud": AUDIENCE + "-admin"}, R.AUDIENCE),
    ("empty-audience", {"aud": ""}, R.REQUIRED_CLAIM),
    ("audience-type", {"aud": 42}, R.AUDIENCE),
    ("audience-member-type", {"aud": [AUDIENCE, 42]}, R.AUDIENCE),
    ("audience-empty-member", {"aud": [AUDIENCE, ""]}, R.AUDIENCE),
    ("empty-subject", {"sub": ""}, R.SUBJECT),
    ("subject-type", {"sub": 42}, R.SUBJECT),
    ("subject-space", {"sub": "foreign subject"}, R.SUBJECT),
    ("subject-control", {"sub": "foreign\nsubject"}, R.SUBJECT),
    ("subject-overlength", {"sub": "s" * 256}, R.SUBJECT),
    ("expired", {"exp": NOW - 31, "iat": NOW - 100, "nbf": NOW - 100}, R.EXPIRED),
    ("not-before-future", {"nbf": NOW + 31}, R.TEMPORAL),
    ("issued-future", {"iat": NOW + 31}, R.TEMPORAL),
    ("invalid-issued-at", {"iat": "not-a-number"}, R.TEMPORAL),
    ("string-issued-at", {"iat": str(NOW - 10)}, R.CLAIM_TYPE),
    ("float-issued-at", {"iat": NOW - 10.5}, R.CLAIM_TYPE),
    ("boolean-issued-at", {"iat": True}, R.CLAIM_TYPE),
    ("negative-issued-at", {"iat": -1}, R.CLAIM_TYPE),
    ("string-expiry", {"exp": str(NOW + 120)}, R.CLAIM_TYPE),
    ("float-expiry", {"exp": NOW + 120.5}, R.CLAIM_TYPE),
    ("string-not-before", {"nbf": str(NOW - 10)}, R.CLAIM_TYPE),
    ("boolean-not-before", {"nbf": False}, R.CLAIM_TYPE),
    ("negative-not-before", {"nbf": -1}, R.CLAIM_TYPE),
    ("too-long-lifetime", {"iat": NOW, "exp": NOW + 301}, R.TEMPORAL),
    ("zero-lifetime", {"iat": NOW + 5, "exp": NOW + 5}, R.TEMPORAL),
    ("impossible-not-before", {"nbf": NOW + 10, "exp": NOW + 5}, R.TEMPORAL),
    ("id-token-substitution", {"typ": "ID"}, R.PURPOSE),
    ("refresh-token-substitution", {"typ": "Refresh"}, R.PURPOSE),
    ("purpose-type", {"typ": True}, R.PURPOSE),
    ("foreign-client", {"azp": "foreign-client"}, R.CLIENT),
    ("client-type", {"azp": [CLIENT]}, R.CLIENT),
    ("scope-array", {"scope": ["trips:read"]}, R.SCOPE),
    ("scope-null", {"scope": None}, R.SCOPE),
    ("scope-tab", {"scope": "openid\ttrips:read"}, R.SCOPE),
    ("scope-unicode", {"scope": "trips:read\u00a0admin"}, R.SCOPE),
]


@pytest.mark.parametrize("name,changes,reason", BAD_CLAIMS, ids=[c[0] for c in BAD_CLAIMS])
def test_signed_negative_claims_fail_for_expected_reason_and_safe_http(
    verifier, token, identity_app, name, changes, reason,
):
    encoded = token(changes)
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(encoded)
    assert failure.value.reason is reason, name
    with TestClient(identity_app) as client:
        response = client.get("/_test/identity", headers={"Authorization": "Bearer " + encoded})
    assert_error(response, 401)
    assert encoded not in response.text


@pytest.mark.parametrize("header", [None, "", "Basic synthetic", "Bearer", "Bearer ",
    "Bearer  value", "Bearer value other", "Bearer value,value", "Digest value", "Bearer \tvalue"])
def test_only_one_well_formed_bearer_header_is_accepted(identity_app, resources, header):
    with TestClient(identity_app) as client:
        response = client.get("/_test/identity", headers={} if header is None else {"Authorization": header})
    assert_error(response, 401)
    resources.session_factory.assert_not_called()


def test_duplicate_headers_and_query_or_cookie_credentials_do_not_authenticate(identity_app, token):
    encoded = token()
    with TestClient(identity_app) as client:
        duplicate = client.get("/_test/identity", headers=[("Authorization", "Bearer " + encoded)] * 2)
        fallback = client.get("/_test/identity", params={"access_token": encoded},
                              headers={"Cookie": "access_token=" + encoded})
    assert_error(duplicate, 401)
    assert_error(fallback, 401)


@pytest.mark.parametrize("value", ["", "not-a-token", "a.b.c", "x" * 8193, None])
def test_malformed_or_oversized_tokens(verifier, value):
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(value)
    assert failure.value.reason is R.MALFORMED


@pytest.mark.parametrize("value", ["not-a-token", "a.b.c", "x" * 8193])
def test_malformed_bearer_tokens_have_safe_http_contract(identity_app, value):
    with TestClient(identity_app) as client:
        assert_error(client.get("/_test/identity", headers={"Authorization": "Bearer " + value}), 401)


def test_wrong_key_and_corrupt_signature(verifier, token, signing_keys, identity_app):
    correct = token()
    prefix, signature = correct.rsplit(".", 1)
    corrupted = prefix + "." + ("A" if signature[0] != "A" else "B") + signature[1:]
    for encoded in (token(key=signing_keys[1]), corrupted):
        with pytest.raises(InvalidAccessToken) as failure:
            verifier.verify(encoded)
        assert failure.value.reason is R.SIGNATURE
        with TestClient(identity_app) as client:
            assert_error(client.get("/_test/identity", headers={"Authorization": "Bearer " + encoded}), 401)


@pytest.mark.parametrize("algorithm", ["none", "HS256", "RS512"])
def test_algorithm_is_fixed_before_key_resolution(profile, token, algorithm):
    # Even the rejected HMAC attack fixture uses ephemeral signing material.
    key = "" if algorithm == "none" else secrets.token_bytes(32) if algorithm == "HS256" else None
    keys = Mock()
    verifier = AccessTokenVerifier(profile, keys)
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(token(algorithm=algorithm, key=key))
    assert failure.value.reason is R.ALGORITHM
    keys.resolve.assert_not_called()


@pytest.mark.parametrize("key_id", ["unknown-key", "", None, "../key", "https://foreign.invalid/key", 42])
def test_unknown_or_untrusted_key_ids(verifier, token, key_id):
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(token(headers={"kid": key_id}))
    assert failure.value.reason is (R.KEY_ID if isinstance(key_id, str) else R.MALFORMED)


def test_missing_key_id_has_no_default_key_fallback(profile, token):
    keys = Mock()
    with pytest.raises(InvalidAccessToken) as failure:
        AccessTokenVerifier(profile, keys).verify(token(headers={"kid": ABSENT}))
    assert failure.value.reason is R.KEY_ID
    keys.resolve.assert_not_called()


@pytest.mark.parametrize("headers", [{"typ": "at+jwt"}, {"jku": "https://foreign.invalid/keys"},
    {"x5u": "https://foreign.invalid/cert"}, {"jwk": {}}, {"x5c": []}, {"crit": ["private"]}])
def test_untrusted_header_extensions_do_not_supply_trust(verifier, token, headers):
    with pytest.raises(InvalidAccessToken) as failure:
        verifier.verify(token(headers=headers))
    assert failure.value.reason is (R.MALFORMED if "crit" in headers else R.HEADER)


@pytest.mark.parametrize("allowance,field,delta,accepted", [
    (30, "exp", -29, True), (30, "exp", -30, False),
    (30, "nbf", 30, True), (30, "nbf", 31, False),
    (30, "iat", 30, True), (30, "iat", 31, False),
    (0, "exp", 0, False), (0, "exp", 1, True),
    (0, "nbf", 0, True), (0, "nbf", 1, False),
    (0, "iat", 0, True), (0, "iat", 1, False),
])
def test_clock_allowance_exact_boundaries(resolver, token, allowance, field, delta, accepted):
    verifier = AccessTokenVerifier(TokenProfile(ISSUER, AUDIENCE, CLIENT, allowance), resolver)
    changes = {field: NOW + delta}
    if field == "exp":
        changes.update(iat=NOW - 100, nbf=NOW - 100)
    encoded = token(changes)
    if accepted:
        assert isinstance(verifier.verify(encoded), VerifiedPrincipal)
    else:
        with pytest.raises(InvalidAccessToken) as failure:
            verifier.verify(encoded)
        assert failure.value.reason is (R.EXPIRED if field == "exp" else R.TEMPORAL)


@pytest.mark.parametrize("allowance,clock_offset,reason", [
    pytest.param(30, -31, R.TEMPORAL, id="maximum-allowance-before-early-boundary"),
    pytest.param(30, -30, None, id="maximum-allowance-at-early-boundary"),
    pytest.param(30, -29, None, id="maximum-allowance-after-early-boundary"),
    pytest.param(30, 0, None, id="maximum-allowance-at-issuance"),
    pytest.param(30, 299, None, id="maximum-allowance-before-nominal-expiry"),
    pytest.param(30, 300, None, id="maximum-allowance-at-nominal-expiry"),
    pytest.param(30, 329, None, id="maximum-allowance-before-expiry-boundary"),
    pytest.param(30, 330, R.EXPIRED, id="maximum-allowance-at-expiry-boundary"),
    pytest.param(30, 331, R.EXPIRED, id="maximum-allowance-after-expiry-boundary"),
    pytest.param(0, -1, R.TEMPORAL, id="zero-allowance-before-issuance"),
    pytest.param(0, 0, None, id="zero-allowance-at-issuance"),
    pytest.param(0, 299, None, id="zero-allowance-before-expiry"),
    pytest.param(0, 300, R.EXPIRED, id="zero-allowance-at-expiry"),
])
def test_maximum_claim_lifetime_combined_clock_boundaries(
    resolver, token, monkeypatch, allowance, clock_offset, reason,
):
    # Keep signed dates fixed; move only the verifier's clock across both edges.
    encoded = token({"iat": NOW, "nbf": NOW, "exp": NOW + 300})
    verifier = AccessTokenVerifier(TokenProfile(ISSUER, AUDIENCE, CLIENT, allowance), resolver)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromtimestamp(NOW + clock_offset, tz=tz)

    monkeypatch.setattr(jwt.api_jwt, "datetime", Clock)
    if reason is not None:
        with pytest.raises(InvalidAccessToken) as failure:
            verifier.verify(encoded)
        assert failure.value.reason is reason
    else:
        principal = verifier.verify(encoded)
        assert principal.issued_at == NOW and principal.expires_at == NOW + 300
        assert principal.expires_at - principal.issued_at == 300
        assert principal.has_permission("trips:read")


@pytest.mark.parametrize("scope", [ABSENT, "", "openid", "trips:reader", "trips:read-extra", "prefix-trips:read", "TRIPS:READ"])
def test_missing_and_similar_scopes_grant_no_permission(identity_app, verifier, token, scope):
    encoded = token({"scope": scope, "realm_access": {"roles": ["trips:read"]}, "groups": ["admin"]})
    assert not verifier.verify(encoded).has_permission("trips:read")
    with TestClient(identity_app) as client:
        assert client.get("/_test/identity", headers={"Authorization": "Bearer " + encoded}).status_code == 200
        assert_error(client.get("/_test/permitted", headers={"Authorization": "Bearer " + encoded}), 403)


@pytest.mark.parametrize("permission", sorted(BUSINESS_PERMISSIONS))
def test_exact_business_scopes_can_be_authorized(identity_app, verifier, token, permission):
    assert verifier.verify(token({"scope": "openid " + permission})).has_permission(permission)
    dependency = require_permission(permission)
    identity_app.get("/_test/exact")(lambda principal=Depends(dependency): {"permitted": True})
    with TestClient(identity_app) as client:
        response = client.get("/_test/exact", headers={"Authorization": "bEaReR " + token({"scope": permission})})
    assert response.status_code == 200 and response.json() == {"permitted": True}


@pytest.mark.parametrize("permission", ["openid", "trips:reader", "", None])
def test_protocol_or_unknown_scope_cannot_be_declared_business_authority(permission):
    with pytest.raises(VerificationConfigurationError):
        require_permission(permission)
    assert LOCAL_SCOPES == BUSINESS_PERMISSIONS | {"openid"}


def test_scope_space_parsing_and_five_minute_lifetime(verifier, token):
    principal = verifier.verify(token({"iat": NOW, "exp": NOW + 300,
                                      "scope": "  openid  trips:read trips:read unknown:scope  "}))
    assert principal.has_permission("trips:read")
    assert not principal.has_permission("unknown:scope")


def test_not_before_is_optional_but_required_dates_cannot_be_null(verifier, token):
    assert verifier.verify(token({"nbf": ABSENT})).expires_at == NOW + 120
    for claim in ("iat", "exp"):
        with pytest.raises(InvalidAccessToken) as failure:
            verifier.verify(token({claim: None}))
        assert failure.value.reason is R.REQUIRED_CLAIM


@pytest.mark.parametrize("allowance", [-1, 31, True, 1.5, "30", None])
def test_clock_configuration_cannot_exceed_or_coerce_allowance(allowance):
    with pytest.raises(VerificationConfigurationError):
        TokenProfile(ISSUER, AUDIENCE, CLIENT, allowance)


@pytest.mark.parametrize("changes", [{"issuer": ""}, {"issuer": "http://foreign.invalid/realm"},
    {"issuer": "https://identity.invalid/realm?private=value"}, {"issuer": "https://synthetic-user@identity.invalid"},
    {"issuer": None}, {"audience": ""}, {"audience": [AUDIENCE]}, {"authorized_client": ""}])
def test_invalid_profile_configuration_is_fixed_and_sanitized(changes):
    fields = dict(issuer=ISSUER, audience=AUDIENCE, authorized_client=CLIENT)
    fields.update(changes)
    with pytest.raises(VerificationConfigurationError) as failure:
        TokenProfile(**fields)
    assert str(failure.value) == "Invalid access-token verification configuration."


@pytest.mark.parametrize("port", ["invalid", "0", "65536"])
def test_invalid_issuer_port_is_configuration_error(port):
    with pytest.raises(VerificationConfigurationError):
        TokenProfile("https://identity.example.invalid:" + port + "/realm", AUDIENCE, CLIENT)


def test_invalid_verifier_dependencies_are_configuration_errors(profile, resolver):
    for configured_profile, keys in ((None, resolver), (profile, object())):
        with pytest.raises(VerificationConfigurationError):
            AccessTokenVerifier(configured_profile, keys)


def test_local_loopback_http_issuer_is_explicit_not_a_discovery_request():
    assert TokenProfile("http://127.0.0.1:8180/realms/synthetic", AUDIENCE, CLIENT).issuer.startswith("http:")


def test_bad_key_configuration_rejects_private_symmetric_weak_or_nonrsa_material(signing_keys):
    weak = rsa.generate_private_key(public_exponent=65537, key_size=1024).public_key()
    nonrsa = ec.generate_private_key(ec.SECP256R1()).public_key()
    for mapping in ({}, {KID: signing_keys[0]}, {KID: b"private-sentinel"}, {KID: weak},
                    {KID: nonrsa}, {"../key": signing_keys[0].public_key()},
                    {str(n): signing_keys[0].public_key() for n in range(17)}):
        with pytest.raises(VerificationConfigurationError) as failure:
            StaticVerificationKeys(mapping)
        assert "private-sentinel" not in str(failure.value)


def test_key_map_is_copied_and_resolution_is_one_bounded_lookup(profile, signing_keys, token):
    original = {KID: signing_keys[0].public_key()}
    static = StaticVerificationKeys(original)
    original.clear()
    keys = Mock(wraps=static)
    assert AccessTokenVerifier(profile, keys).verify(token()).subject == "synthetic-subject"
    keys.resolve.assert_called_once_with(KID)


@pytest.mark.parametrize("failure", ["unavailable", "invalid-key", "internal-verifier", "not-configured"])
def test_key_provider_and_internal_failures_are_500_not_invalid_credentials(
    identity_app, profile, token, monkeypatch, caplog, failure,
):
    caplog.set_level(logging.INFO, logger="travel_concierge_api")
    keys = Mock()
    if failure == "unavailable":
        keys.resolve.side_effect = RuntimeError("private-provider-sentinel")
    else:
        keys.resolve.return_value = b"private-key-sentinel"
    verifier = AccessTokenVerifier(profile, keys)
    if failure == "internal-verifier":
        monkeypatch.setattr(verifier, "verify", Mock(side_effect=RuntimeError("private-verifier-sentinel")))
    dependencies = identity_app.state.dependencies
    identity_app.state.dependencies = AppDependencies(resource_factory=dependencies.resource_factory,
        access_token_verifier=None if failure == "not-configured" else verifier)
    with TestClient(identity_app) as client:
        response = client.get("/_test/identity", headers={"Authorization": "Bearer " + token()})
    assert_error(response, 500)
    assert "private-" not in response.text + caplog.text
    assert any(record.name == "travel_concierge_api" for record in caplog.records)


def test_authentication_redaction_and_challenge_ignore_raw_exception_data(identity_app, token, caplog, resources):
    caplog.set_level(logging.INFO, logger="travel_concierge_api")
    encoded = token({"sub": "private-subject-sentinel", "typ": "ID"})
    @identity_app.get("/_test/raw-error")
    def raw():
        raise HTTPException(401, detail=encoded, headers={"WWW-Authenticate": encoded})
    with TestClient(identity_app) as client:
        for path in ("/_test/identity", "/_test/raw-error"):
            response = client.get(path, headers={"Authorization": "Bearer " + encoded})
            assert_error(response, 401)
            assert encoded not in response.text + caplog.text
            assert "private-subject-sentinel" not in response.text + caplog.text
    resources.session_factory.assert_not_called()
    assert len([record for record in caplog.records if record.name == "travel_concierge_api"]) == 2


def test_verifier_construction_and_production_routes_remain_unconfigured_by_default(settings, resources):
    app = create_app(settings, dependencies=AppDependencies(resource_factory=lambda settings: resources))
    assert app.state.dependencies.access_token_verifier is None
    assert set(app.openapi()["paths"]) == {
        "/health/live", "/health/ready", "/api/v1/trips", "/api/v1/trips/{trip_id}",
        "/api/v1/accounts", "/api/v1/me",
    }
    assert "securitySchemes" not in app.openapi().get("components", {})


def test_fresh_identity_import_discovers_no_application_environment_keys_files_or_network(tmp_path):
    code = r'''
import os,sys
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import rsa
original = os._Environ.__getitem__
def guarded(environment,key):
    if key.startswith(('OIDC_','JWT_')) or key in {'APP_ENV','DATABASE_URL'}:
        raise AssertionError('Identity import read application configuration.')
    return original(environment,key)
def audit(event,args):
    if event in {'socket.connect','socket.bind','socket.getaddrinfo','subprocess.Popen'}:
        raise AssertionError('Identity import started external work.')
    if event=='open' and isinstance(args[0],(str,bytes)):
        path=Path(os.fsdecode(args[0]))
        if '.secrets' in path.parts or path.name.startswith('.env'):
            raise AssertionError('Identity import opened private configuration.')
sys.addaudithook(audit)
with patch.object(os._Environ,'__getitem__',guarded), patch.object(rsa,'generate_private_key',side_effect=AssertionError('Import generated a key.')):
    import travel_concierge_security.identity
'''
    result = subprocess.run([sys.executable, "-I", "-B", "-c", code], cwd=tmp_path,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    assert result.stdout == result.stderr == ""
