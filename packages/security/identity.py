"""Offline local RS256 access-token boundary; no accounts, discovery or I/O.

JWT parsing, signature verification and standard claim checks belong to PyJWT.
Unverified headers select only a bounded, explicitly trusted key identifier.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
import re
from types import MappingProxyType
from typing import Protocol
from urllib.parse import urlsplit

from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
import jwt

BUSINESS_PERMISSIONS = frozenset({
    "account:bootstrap", "account:read", "trips:create", "trips:read",
})
LOCAL_SCOPES = BUSINESS_PERMISSIONS | {"openid"}
MAX_TOKEN_CHARACTERS = 8192
MAX_TOKEN_LIFETIME_SECONDS = 300


class VerificationConfigurationError(ValueError):
    def __init__(self) -> None:
        super().__init__("Invalid access-token verification configuration.")


class RejectionReason(str, Enum):
    MALFORMED = "malformed"
    ALGORITHM = "algorithm"
    HEADER = "header"
    KEY_ID = "key_id"
    SIGNATURE = "signature"
    REQUIRED_CLAIM = "required_claim"
    ISSUER = "issuer"
    AUDIENCE = "audience"
    SUBJECT = "subject"
    EXPIRED = "expired"
    TEMPORAL = "temporal"
    CLAIM_TYPE = "claim_type"
    PURPOSE = "purpose"
    CLIENT = "client"
    SCOPE = "scope"


class InvalidAccessToken(Exception):
    """Fixed text; reason is for deterministic tests, never an HTTP detail."""
    def __init__(self, reason: RejectionReason) -> None:
        super().__init__("Access token rejected.")
        self.reason = reason


def _identifier(value: object, limit: int = 255) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[!-~]{1," + str(limit) + r"}", value) is not None


def _key_id(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", value) is not None


def _public_key(value: object) -> RSAPublicKey:
    if not isinstance(value, RSAPublicKey) or value.key_size < 2048:
        raise VerificationConfigurationError()
    return value


@dataclass(frozen=True, slots=True, repr=False)
class TokenProfile:
    issuer: str
    audience: str
    authorized_client: str
    clock_allowance_seconds: int = 0

    def __post_init__(self) -> None:
        try:
            url = urlsplit(self.issuer)
            valid = (
                _identifier(self.issuer, 2048)
                and bool(url.hostname)
                and (url.port is None or 1 <= url.port <= 65535)
                and (url.scheme == "https" or (
                    url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
                ))
                and not url.username and not url.password and not url.query and not url.fragment
                and _identifier(self.audience) and _identifier(self.authorized_client)
                and type(self.clock_allowance_seconds) is int
                and 0 <= self.clock_allowance_seconds <= 30
            )
        except (TypeError, ValueError, AttributeError):
            valid = False
        if not valid:
            raise VerificationConfigurationError()


class VerificationKeys(Protocol):
    """Trusted, bounded lookup. No token-supplied URL or discovery fallback."""
    def resolve(self, key_id: str) -> RSAPublicKey | None: ...


class StaticVerificationKeys:
    """Copy at most 16 preconfigured RSA public keys; never accept private keys."""
    def __init__(self, keys: Mapping[str, RSAPublicKey]) -> None:
        if not isinstance(keys, Mapping) or not 1 <= len(keys) <= 16:
            raise VerificationConfigurationError()
        copied = {}
        for key_id, key in keys.items():
            if not _key_id(key_id):
                raise VerificationConfigurationError()
            copied[key_id] = _public_key(key)
        self._keys = MappingProxyType(copied)

    def resolve(self, key_id: str) -> RSAPublicKey | None:
        return self._keys.get(key_id)


@dataclass(frozen=True, slots=True, repr=False)
class VerifiedPrincipal:
    """Verified provider identity, explicitly NOT a persisted internal account."""
    issuer: str
    subject: str
    authorized_client: str
    audiences: tuple[str, ...]
    scopes: frozenset[str]
    issued_at: int
    expires_at: int

    def has_permission(self, permission: str) -> bool:
        return permission in BUSINESS_PERMISSIONS and permission in self.scopes


class AccessTokenVerifier:
    def __init__(self, profile: TokenProfile, keys: VerificationKeys) -> None:
        if not isinstance(profile, TokenProfile) or not callable(getattr(keys, "resolve", None)):
            raise VerificationConfigurationError()
        self.profile = profile
        self._keys = keys

    def verify(self, token: str) -> VerifiedPrincipal:
        if not isinstance(token, str) or not token or len(token) > MAX_TOKEN_CHARACTERS:
            raise InvalidAccessToken(RejectionReason.MALFORMED)
        try:
            header = jwt.get_unverified_header(token)
        except jwt.InvalidTokenError:
            raise InvalidAccessToken(RejectionReason.MALFORMED) from None
        if header.get("alg") != "RS256":
            raise InvalidAccessToken(RejectionReason.ALGORITHM)
        if header.get("typ") != "JWT" or set(header) - {"alg", "typ", "kid"}:
            raise InvalidAccessToken(RejectionReason.HEADER)
        key_id = header.get("kid")
        if not _key_id(key_id):
            raise InvalidAccessToken(RejectionReason.KEY_ID)
        # Exactly one lookup. Provider/configuration failures remain internal errors,
        # not forged evidence that a caller's credentials are invalid.
        key = self._keys.resolve(key_id)
        if key is None:
            raise InvalidAccessToken(RejectionReason.KEY_ID)
        key = _public_key(key)
        try:
            claims = jwt.decode(
                token, key, algorithms=["RS256"],
                issuer=self.profile.issuer, audience=self.profile.audience,
                leeway=self.profile.clock_allowance_seconds,
                options={"require": ["iss", "sub", "aud", "exp", "iat", "typ", "azp"]},
            )
        except jwt.InvalidSignatureError:
            raise InvalidAccessToken(RejectionReason.SIGNATURE) from None
        except jwt.MissingRequiredClaimError:
            raise InvalidAccessToken(RejectionReason.REQUIRED_CLAIM) from None
        except jwt.InvalidIssuerError:
            raise InvalidAccessToken(RejectionReason.ISSUER) from None
        except jwt.InvalidAudienceError:
            raise InvalidAccessToken(RejectionReason.AUDIENCE) from None
        except jwt.exceptions.InvalidSubjectError:
            raise InvalidAccessToken(RejectionReason.SUBJECT) from None
        except jwt.ExpiredSignatureError:
            raise InvalidAccessToken(RejectionReason.EXPIRED) from None
        except (jwt.ImmatureSignatureError, jwt.InvalidIssuedAtError):
            raise InvalidAccessToken(RejectionReason.TEMPORAL) from None
        except jwt.InvalidTokenError:
            raise InvalidAccessToken(RejectionReason.MALFORMED) from None
        # PyJWT accepts some coercible NumericDates. This local profile does not.
        if any(type(claims[name]) is not int or claims[name] < 0 for name in ("exp", "iat")):
            raise InvalidAccessToken(RejectionReason.CLAIM_TYPE)
        if "nbf" in claims and (type(claims["nbf"]) is not int or claims["nbf"] < 0):
            raise InvalidAccessToken(RejectionReason.CLAIM_TYPE)
        if not 0 < claims["exp"] - claims["iat"] <= MAX_TOKEN_LIFETIME_SECONDS:
            raise InvalidAccessToken(RejectionReason.TEMPORAL)
        if "nbf" in claims and claims["nbf"] >= claims["exp"]:
            raise InvalidAccessToken(RejectionReason.TEMPORAL)
        if not _identifier(claims["sub"]):
            raise InvalidAccessToken(RejectionReason.SUBJECT)
        audiences = claims["aud"] if isinstance(claims["aud"], list) else [claims["aud"]]
        if not all(_identifier(aud) for aud in audiences):
            raise InvalidAccessToken(RejectionReason.AUDIENCE)
        if claims["typ"] != "Bearer":
            raise InvalidAccessToken(RejectionReason.PURPOSE)
        if not isinstance(claims["azp"], str) or claims["azp"] != self.profile.authorized_client:
            raise InvalidAccessToken(RejectionReason.CLIENT)
        scope = claims.get("scope", "")
        if not isinstance(scope, str) or any(not 32 <= ord(c) <= 126 for c in scope):
            raise InvalidAccessToken(RejectionReason.SCOPE)
        return VerifiedPrincipal(
            issuer=claims["iss"], subject=claims["sub"], authorized_client=claims["azp"],
            audiences=tuple(audiences), scopes=frozenset(scope.split(" ")) - {""},
            issued_at=claims["iat"], expires_at=claims["exp"],
        )
