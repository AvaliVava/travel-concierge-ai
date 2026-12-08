# Offline API identity boundary: Milestone 3D.1

Recorded: 2026-12-08. Status: **implemented for offline verification only**.
Authority: the owner's explicit 3D.1 task and dependency-recovery permissions,
[Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
and [accepted local design, ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md).
Exact execution evidence and limitations: [3D.1 baseline](../engineering-log/MILESTONE_3D1_BASELINE.md).
Historical 3C restrictions remain historical; this task authorizes only 3D.1.

## Implementation and trust boundaries

- [Identity module](../../packages/security/identity.py): `TokenProfile`,
  `VerificationKeys`, `StaticVerificationKeys`, `AccessTokenVerifier` and immutable
  `VerifiedPrincipal`. Parsing, signing algorithms, signature verification and
  standard time/issuer/audience validation are performed by PyJWT, not custom JWT
  parsing or cryptography.
- [API dependencies](../../services/api/app/api/dependencies.py): optional
  `AppDependencies.access_token_verifier`, `get_verified_principal`, and
  `require_permission`. Construction is explicit; there is no OIDC environment,
  key, provider, cookie or database fallback.
- [Error projection](../../services/api/app/middleware/errors.py) adds only fixed
  401/403 contracts. No public authentication demonstration endpoint is added.
- The [existing synthetic routes](../../services/api/app/api/v1/trips.py) remain
  deliberately unauthenticated. Do not expose them as a secure customer service.
  Only test-owned routes exercise the new dependencies in this checkpoint.

## Exact local token profile

This is a Keycloak-shaped **synthetic offline profile**, not a verified realm or
provider integration. No running Keycloak, client, account or issuer is configured.
Real claim/mapper interoperability remains a separately authorized integration
gate. Other valid OIDC/JWT profiles are not implicitly accepted.

| Field | Required local rule |
| --- | --- |
| Transport | Exactly one Authorization header; case-insensitive Bearer scheme, one separating space and a nonempty ASCII token without whitespace or commas. No query/cookie credentials. |
| Input bound | At most 8,192 token characters; oversized input rejected before parsing/key lookup. This is an API parser bound, not the future 3,800-byte browser-cookie budget. |
| Header algorithm | Exact `RS256`; verification receives the fixed `algorithms=["RS256"]` allowlist. No token-driven algorithm selection. |
| Header type | Exact `JWT`, necessary but not sufficient for access-token purpose. |
| Header key ID | Required bounded identifier: 1-128 ASCII letters/digits/underscore/dot/hyphen. It must resolve to a configured trusted key. No default key. |
| Other headers | Unsupported extensions, embedded keys and key URLs rejected; no `jku`, `x5u`, `jwk`, `x5c`, `crit` or discovery behavior. PyJWT may reject malformed/critical headers first. |
| Trusted key | RSA public-key object, at least 2,048 bits. Private/symmetric/non-RSA/weak keys are invalid configuration. |
| `iss` | Required string, exactly equal to the configured issuer; no prefix matching or normalization. Configuration requires an absolute HTTPS issuer or explicit loopback HTTP issuer, with no userinfo/query/fragment. |
| `aud` | Required string or string array containing the exact configured FastAPI audience. No substring matching; empty/invalid audience members rejected. Additional audiences do not create authority. |
| `sub` | Required case-sensitive opaque identifier: 1-255 printable non-space ASCII characters. It is not an email or database account UUID. |
| `exp`, `iat` | Required nonnegative integer NumericDates; booleans, floats and coercible numeric strings are rejected. Standard expiry/future-issuance checks stay enabled. |
| `nbf` | Optional; if present, same strict NumericDate type and future-time check; must precede expiry. |
| API claim lifetime | `0 < exp - iat <= 300` seconds; the owner explicitly confirmed this local API policy during final audit qualification closure. It is separate from future BFF browser-session expiry. |
| Clock allowance | Explicit integer 0-30 seconds, default zero. No rounding/coercion. PyJWT's expiry boundary rejects `exp <= now - allowance`; `iat`/`nbf` may equal `now + allowance`. Allowance is not refresh or a new token lifetime. |
| Payload `typ` | Required exact signed value `Bearer`. `ID`, `Refresh`, missing or other purpose values rejected even with an otherwise valid signature and API audience. |
| Payload `azp` | Required exact signed string equal to the configured authorized client. No caller-supplied client binding. |
| `scope` | Optional ASCII space-separated string. Missing/empty means no permissions; malformed types/control/non-ASCII characters rejected. Repeated spaces/scopes are harmless. |

The signature and all checks must succeed before a `VerifiedPrincipal` is
returned. PyJWT also validates relevant optional standard claims under its
defaults. Rejection reasons are bounded internal test diagnostics, never HTTP
details. Public-key/profile/principal objects do not print claim/key values.

### API claim lifetime is not browser-session expiry

On 2026-12-08 the owner confirmed the local API maximum of 300 seconds for
`exp - iat`, a maximum clock allowance of 30 seconds, and the separate nature of
future Next.js BFF browser-session expiry. This clarification changes no verifier,
authorization or production behavior and authorizes no BFF implementation.

Clock tolerance affects when a correctly signed token is accepted; it does not
change its signed claim lifetime. With `iat = nbf = T`, `exp = T + 300` and a
30-second allowance, all other checks succeeding:

| Verification clock | Result |
| --- | --- |
| `T - 31` | Rejected as not yet valid |
| `T - 30` | Accepted at the early boundary |
| `T + 300` | Accepted within expiry tolerance |
| `T + 329` | Accepted just before the expiry boundary |
| `T + 330` | Rejected as expired, including at equality |

This constructed acceptance interval is `[T - 30, T + 330)`: 360 seconds on the
verifier's clock, not a 360-second claim lifetime, refresh or session extension.
With the default zero allowance, the same token is accepted only in `[T, T + 300)`.
Other claim restrictions can narrow acceptance further. The
[combined regression cases](../../tests/unit/test_identity.py) keep the signed
300-second dates fixed and move only a controlled verification clock, retaining
real RSA signature verification and standard temporal validation at both edges.

Future browser sessions need their own expiry enforcement; this API check does
not implement or extend that expiry. Browser logout cannot itself revoke a copied
bearer token that still satisfies the API's checks. This remains local policy,
not production readiness or real Keycloak interoperability evidence.

## Trusted key interface

`VerificationKeys.resolve(key_id)` returns an RSA public key or `None` for an
unknown key. The implemented static provider copies an immutable mapping of
1-16 keys. Each eligible token performs exactly one lookup. Unknown/invalid
headers cannot trigger network, filesystem or fallback resolution.

The interface is trusted application configuration, not a model/user plugin.
Future providers must preserve bounded lookup, timeouts, trusted issuer/key
binding and failure semantics under separate authorization. Runtime JWKS
fetching, discovery, cache refresh and key rotation are **not implemented**.

## Identity is not an account or ownership grant

The returned principal contains only verified issuer, subject, authorized client,
audiences, scopes, issued-at and expiry. It has no internal account ID and cannot
bootstrap an account, reactivate one, claim legacy drafts or establish ownership.

Accepted local scope vocabulary remains:

- `openid`: protocol scope only; `has_permission("openid")` is false.
- `account:bootstrap`, `account:read`, `trips:create`, `trips:read`: exact business
  permissions. Their actual operations are not implemented by this boundary.

`require_permission` accepts only a declared business permission and checks exact
membership. Unknown scope strings can be present in a token but grant no business
authority. Similar names, roles, groups and other claims never create permissions.
Resource-specific authorization belongs to 3E; delegation/payer policy is later.

## HTTP errors and internal failures

All errors retain the existing `{error: {code, message, details}, request_id}`
envelope and server-generated `X-Request-ID`.

| Condition | HTTP | Code / behavior |
| --- | --- | --- |
| Missing/malformed/duplicate credentials, rejected signature/claims/key ID | 401 | `authentication_required`; `Authentication required.`; empty details; fixed `WWW-Authenticate: Bearer` |
| Verified identity lacks required exact permission | 403 | `permission_denied`; `Permission denied.`; empty details; no authentication challenge |
| Unconfigured verifier, invalid trusted key configuration, provider/programming failure | 500 | Existing sanitized `internal_error`; never silently converted into 401; no authentication challenge |

Tokens, keys, raw exceptions, identities and arbitrary error headers/details are
not echoed. Existing 404/405/422/500/503 behavior remains, including Allow for 405.
Configuration errors are fixed-text exceptions. Application code must not treat
an internal verifier failure as proof that credentials are invalid.

## Verification and limitations

New [offline tests](../../tests/unit/test_identity.py) generate RSA keys only in
memory and use synthetic issuer/client/audience/subject values. They retain
normal library parsing and verification. An isolated adversarial JWS signer is
used only to generate malformed claims/headers that PyJWT's normal encoder
refuses; it is never used for verification. A controlled test clock patches only
PyJWT's clock and leaves standard temporal checks enabled.

The default pytest directories include the new tests. They require no network,
Keycloak, PostgreSQL, Docker, credentials or test account. Existing import guards,
OpenAPI and transaction/HTTP contracts remain required. New flat security modules
are discovered by the existing explicit package mapping and installed verifier.

This boundary does not revoke copied bearer tokens or validate browser sessions.
The accepted local replay limitation remains; no BFF, refresh, logout, accounts,
ownership, migrations, provider provisioning or production readiness is claimed.
Real Keycloak claims/signing keys, browsers, TLS, runtime JWKS and production
identity remain unverified and separately gated. All 17 OPEN identifiers remain.
