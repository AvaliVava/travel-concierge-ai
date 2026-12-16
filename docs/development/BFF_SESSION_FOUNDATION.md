# Offline BFF session foundation - Milestone 3D.2a

Recorded: 2026-12-08. Qualification update: 2026-12-12.
Status: **implemented and offline-verified; qualification corrections pending owner review**.
Authority: the owner's explicit 3D.2a implementation instruction, the
[Foundation Specification](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md)
and [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md).
The preceding 3D.2 readiness assessment was a proposal, not implementation authority.
Only this task's configuration, identity-only session and offline test scope is implemented.
See the [execution record](../engineering-log/MILESTONE_3D2A_BASELINE.md).

## Modules and explicit inputs

- [Configuration](../../apps/web/src/lib/auth/config.server.ts):
  `createAuthConfiguration(unknown)` validates an exact configuration object.
- [Session codec](../../apps/web/src/lib/auth/session.server.ts):
  `createSessionCodec(configuration, clock)` exposes only `seal` and `open`.
- [Cookie policy](../../apps/web/src/lib/auth/cookies.server.ts): attributes and
  matching deletion metadata only; it never reads or writes browser cookies.

All three modules use the real `server-only` marker. No module reads environment
variables, private files or secrets, generates keys, starts timers, creates a
provider client or contacts a service on import. No module is wired into a page
or Route Handler. Configuration and the trusted integer-seconds clock are
explicitly injected; there is no environment or default-secret fallback.

Required configuration fields:

| Field | Contract |
| --- | --- |
| `origin` | Exact canonical origin, including any non-default port; no path, trailing slash, userinfo, query or fragment |
| `issuer` | Explicit canonical absolute issuer URL, without query/fragment delimiters (even empty); exact stored identity binding, not a discovery request |
| `clientId` | Nonempty printable non-space ASCII identifier, at most 255 characters |
| `deploymentProfile` | Exact `https` or `local-loopback-http` |
| `sessionKey` | Dedicated application-session key: exactly 32 bytes, canonical unpadded base64url encoding (43 characters) |
| `sessionLifetimeSeconds` | Explicit integer 1-300; no default or coercion |
| `cookieValueMaxBytes` | Explicit integer 1-3800; smaller budgets may make issuance impossible and fail closed |

HTTPS profile requires HTTPS origin and issuer. The explicit local HTTP profile
requires an HTTP origin on literal `127.0.0.1` or `[::1]`; an HTTP issuer must
also be on one of those literal loopbacks. HTTPS issuers remain permissible.
`localhost`, shortened/alternative IPv4 spellings, arbitrary names and all-interface
addresses are not silently interpreted as loopback. No hostname is resolved.

The factory keeps independent key-byte copies in a private WeakMap; public
configuration serialization has no key field. Its internal server-only key
bridge returns another copy. Structural lookalikes cannot replace a registered
configuration. Input validation establishes encoding/length, **not entropy or
that a caller has kept a key secret**. Provisioning/rotation remains deferred.
Never reuse this key for OIDC transactions, another environment or another purpose.

## Identity-only payload and cryptography

Exact decrypted payload keys:

| Key | Meaning |
| --- | --- |
| `v` | Numeric schema version, exactly 1 |
| `sid` | Caller-supplied opaque session identifier, canonical 32-byte base64url |
| `identity` | Exact `issuer`, `subject`, `clientId` reference; issuer/client must match configuration, subject is a nonempty 1-255 character printable non-space ASCII identifier |
| `iat`, `exp` | Absolute nonnegative integer Unix seconds, issued by the injected clock |
| `csrf` | Caller-supplied session-bound CSRF material, canonical 32-byte base64url |

`seal` accepts only `sessionId`, `trustedIdentity` and `csrfToken`; issue/expiry
times cannot be overridden by its caller. The caller is responsible for supplying
an identity already established by a future trusted authentication boundary and
securely generated independent identifier/CSRF material. **The codec does not
verify an identity provider, authenticate a person or create an internal account.**

Access/ID/refresh tokens, authorization codes, PKCE verifier, state, nonce and
account/ownership fields are excluded. Extra/missing fields are rejected, including
otherwise valid authenticated payloads. Identity fields and returned payloads
are frozen. Decrypted objects are server-private, not safe client props or log data.

`jose@6.3.1` supplies standard compact authenticated JWE with `alg=dir` and
`enc=A256GCM`. There is no custom cipher or JWT parser. Protected headers have
exactly `alg`, `enc`, `typ=tc-session+jwe` and the authenticated application
`origin` binding. Unknown headers, algorithms, encryption profiles and versions
are not accepted. There is no compression, key discovery, key fallback or rotation.
The library generates encryption IVs during explicit issuance, not import.

The independent audit accepted the implementation with two Low qualifications.
The 2026-12-12 corrections reject empty issuer delimiters (L1) and replace a
multi-fault encryption negative fixture with a valid same-key alternative (L2).
The production encryption profile is unchanged. See the
[qualification-closure record](../engineering-log/MILESTONE_3D2A_BASELINE.md#qualification-closure---2026-12-12)
for the original test weakness, independent production observations and isolated
mutation evidence; the original passing test alone did not establish the allowlist.

## Expiry and cookie budget

At issuance: `iat = clock()` and `exp = iat + configuredLifetime`.
At opening: require `iat <= now < exp` and a positive duration no greater than
the configured maximum, never above 300 seconds. A zero-tolerance library check
and strict application claim checks remain enabled. Reject at expiry equality.
The clock uses bounded safe integer Unix seconds; it is never an implicit
system clock. Invalid clocks are internal configuration errors, not valid sessions.

Opening a cookie does not issue a replacement or change its timestamps. No
sliding expiration or refresh operation exists. The
[API's 30-second allowance](API_IDENTITY_BOUNDARY.md) does not extend this browser
session. It is independent of API JWT lifetime and future OIDC transaction expiry.

The compact value is cookie-safe ASCII. Its complete serialized UTF-8 byte length
must fit the configured limit, at most **3800 bytes**, before return or decryption.
It is never truncated, split or chunked. Tests accept an actually encrypted
3800-byte value and reject 3801 bytes, plus oversized valid issuance.

Expected session failures have fixed text `Session rejected.` and bounded internal
reasons; raw values/key material/library exception text are not projected. Wrong
keys and authentication-tag tampering are rejected without pretending to
distinguish their cryptographic cause. Configuration/clock errors have fixed text;
unexpected internal failures are not silently accepted or mislabeled credentials.
Future HTTP handlers still need their own sanitized error projection.

## Future cookie policy, not live cookie handling

Both profiles specify HttpOnly, SameSite=Lax, Path=/ and omit Domain (host-only).
HTTPS uses Secure and `__Host-tc_session`. Explicit local HTTP uses
`tc_session_local` without Secure; the absence of Secure is a local-only limitation,
not production approval. Host-only cookies are **not isolated by port**.

Creation metadata uses absolute expiry and only the remaining lifetime for Max-Age.
Deletion uses the same name/path/security attributes, Max-Age=0 and epoch expiry.
No route writes either cookie. No CSRF request verification or logout is implemented.
Cookie deletion cannot revoke a copied cookie or terminate provider SSO. Those
accepted local replay limitations remain; there is no server session/revocation store.

## Tests and reproduction

The separate [Node Vitest configuration](../../apps/web/vitest.server.config.ts)
uses Node and the package's real `react-server` condition; it does not mock
encryption or replace the production marker. Existing jsdom setup is unchanged.
`npm test` now runs components then server tests; focused scripts remain available.

Use the existing pinned Node 26.14.0/npm 11.21.3 distribution described in
[frontend setup](FRONTEND_SETUP.md). In a **fresh disposable workspace copy**
containing these reviewed sources and the root lock, with that runtime on PATH:

```powershell
npm ci --ignore-scripts --no-audit --no-fund --update-notifier=false --registry=https://registry.npmjs.org
npm run test:server --workspace @travel-concierge/web
npm test
npm run typecheck
npm run lint
npm run build
```

Installation needs registry/cache access. Tests/build do not need application
services, real credentials or a valid environment-based auth configuration.
Do not sync or replace the owner's protected environments. This run installed
only into the ignored checkpoint copy and verified its source bytes against the
working tree. Tests cover real encryption, negative claims/headers, exact boundaries,
key-copy isolation, cookie attributes and fresh-process import guards. Next server
imports compiled; an isolated client import was rejected by the real build guard.
These do not establish browser or real-provider interoperability.

## Deferred decisions

3D.2b still needs separately approved OIDC library/version, state/nonce/PKCE,
transaction storage/TTL/replay behavior, client authentication, trusted metadata
and key retrieval, transport bounds and callback contracts. Login/callback/logout,
CSRF request validation, provider provisioning and account UI remain absent.
Provider access-token retention is **not implemented**: adding any token would
need an explicitly reviewed payload/version and budget decision, not an extra
field silently added to version 1. Accounts/ownership/migrations remain 3E;
real OIDC/browser acceptance remains 3F. All 17 OPEN identifiers and production
identity/delegation decisions remain preserved. Nothing is production-ready.
