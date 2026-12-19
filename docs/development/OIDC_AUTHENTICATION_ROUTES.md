# Offline OIDC protocol and authentication controllers - 3D.2c

Recorded: 2026-12-17. **Implemented offline controllers, not enabled Next.js routes.**
Authority: the owner's bounded 3D.2c task and approved local profile, following the
[Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md),
[session contract](BFF_SESSION_FOUNDATION.md) and
[transaction contract](OIDC_TRANSACTION_SECURITY.md). Actual evidence, failures,
and activation gates are in the [3D.2c baseline](../engineering-log/MILESTONE_3D2C_BASELINE.md).

## Implemented modules and trusted inputs

- [OIDC configuration](../../apps/web/src/lib/auth/oidc-config.server.ts):
  `createOidcConfiguration({context,metadata,clientSecret})` accepts an exact
  trusted object; validates/freeze-copies its public profile and keeps the secret
  in a private WeakMap. Structural copies cannot impersonate registered config.
- [OIDC adapter](../../apps/web/src/lib/auth/oidc-client.server.ts):
  `createOidcClient(configuration,transport,clock)` provides `authorizationUrl`
  and `exchange`. Transport is mandatory and explicitly injected, with no default
  native fetch or provider fallback. The clock is integer Unix seconds.
- [Runtime owner](../../apps/web/src/lib/auth/auth-runtime.server.ts):
  `createAuthRuntime({protocol,session,monotonicClock,sessionClock,transport})`
  owns one accepted transaction store/manager and session codec. No global
  registration, per-request store or reconfiguration API. Close is permanent.
- [HTTP security](../../apps/web/src/lib/auth/auth-http.server.ts): bounded raw
  query/form/cookie parsing, exact Origin/target checks, CSRF equality, fixed cookie
  serialization and security headers. An explicit local Next bridge is described below.
- [Handlers](../../apps/web/src/lib/auth/auth-handlers.server.ts):
  `createAuthenticationHandlers(runtime)` returns `login`, `callback`, `logout`,
  each `(Request) => Promise<Response>`. These are server-private factories, not
  App Router exports. Multiple factories may use the same explicitly supplied owner.

All new modules retain the real server-only boundary and are inert on import.
No environment/private-file reads, provider discovery, service startup or network
operation occurs on import. A caller must deliberately supply secrets and clocks.
No account, provider token or resource permission is created by configuration.

Trusted context remains origin/issuer/client/redirect/profile from 3D.2b. This
runtime requires the exact callback path `/auth/callback`, session lifetime 300
and cookie budget 3800. Session and transaction contexts must agree exactly.
No user-selected provider, scope, callback or return destination exists.

## Provider metadata and library policy

Exact dependency: openid-client 6.9.1; transitive oauth4webapi 3.8.9; existing
jose 6.3.1 unchanged. Protocol configuration accepts these metadata fields only:
issuer, authorization_endpoint, token_endpoint, jwks_uri,
authorization_response_iss_parameter_supported, response_types_supported,
code_challenge_methods_supported, id_token_signing_alg_values_supported and
token_endpoint_auth_methods_supported. Required capabilities are respectively
true, code, S256, RS256 and client_secret_basic.

Endpoints must be canonical, without userinfo/query/fragment, on the exact trusted
issuer origin. No callback value selects them. Metadata is injected and reviewed;
**automatic discovery is not implemented**. Real realm metadata and client setup
remain a separately authorized integration task.

Each exchange constructs an ephemeral library Configuration with explicit Basic
client authentication, `id_token_signed_response_alg=RS256`, zero clock tolerance,
and `enableNonRepudiationChecks`. Never rely on TLS-only defaults for ID-token
signature verification. Trusted JWKS retrieval uses the same bounded transport;
the library validates/selects its signing key. There is no application persistent
JWKS cache, token-header URL lookup or untrusted key-source fallback. Actual
provider rotation/availability remains unverified, not production evidence.

## Flow, correlation and verified identity

1. Validated same-origin POST login calls the existing manager's begin once.
2. Authorization URL contains response_type=code, response_mode=query, scope=openid,
   the exact redirect URI, existing state/nonce and S256 challenge.
3. Callback parses duplicates before selecting values. Exactly one state, iss,
   and code-or-error are required. Unknown parameters are rejected; bounded
   error_description/error_uri/session_state are tolerated but never echoed/fetched.
4. Exact response issuer and dedicated browser-binding cookie are checked.
5. The same owner atomically consumes the receipt before any token exchange.
6. Library exchange uses the consumed verifier and expected nonce; ID token required.
7. Mandatory signature, issuer, single BFF audience and temporal checks succeed.
8. The nonce helper compares the original consumed nonce with the verified claim.
9. Fresh independent 32-byte session ID and CSRF values enter the unchanged codec.
10. Session cookie is issued and the browser redirected to fixed `/account`.

State authority is the existing digest lookup plus browser/context binding in the
store, not a claim that a callback state compared with itself authenticates a flow.
Only after that successful consumption is the already-correlated state supplied
as the library's expectedState. No second, weaker state store is introduced.

ID token: RS256, required bounded kid, no unapproved key/header extensions; typ
may be absent or JWT. Require exact iss, nonempty printable subject up to 255
characters, aud equal to the configured BFF client (string or one-element array),
and exact azp when present. Missing azp is permitted for this single audience.
Require nonnegative safe integer iat/exp, iat <= now < exp and exp > iat. Validate
optional nbf strictly and reject equality with expiry. No implicit 30-second
allowance. Library checks and application profile checks are both retained.

The API's separately approved `exp-iat <= 300` access-token policy is **not**
silently imposed on ID tokens. The newly issued browser session remains exactly
300 seconds independently. The signed ID token is not the API's Bearer token.

Only issuer/subject/clientId are projected as identity. Raw access/ID/refresh
tokens remain transient exchange data, never returned to a caller/session/store
or used for business API forwarding. Private transaction context is discarded
after use, not restored after failure. Discarding references is not memory erasure.

## HTTP contracts, cookies and failures

These paths describe factory behavior; they are **not currently registered routes**.

| Factory/path | Method | Contract |
| --- | --- | --- |
| login /auth/login | GET | Read-only confirmation HTML; no transaction/cookie |
| login /auth/login | POST | Exact Origin; optional Fetch Metadata must be same-origin; empty urlencoded form; 303 to trusted authorization endpoint + opaque transaction cookie |
| callback /auth/callback | GET | Correlation/consume/exchange/verify; 303 /account + identity-only session cookie |
| logout /auth/logout | GET | Read-only confirmation; valid session supplies only hidden CSRF material |
| logout /auth/logout | POST | Exact Origin and valid-session CSRF; matching local session-cookie deletion; 303 / |

Request targets match trusted origin/path. Supplied Host must match; forwarded
headers never select configuration. Query/code/cookie headers are bounded at
8192 characters/bytes, codes at 2048 characters; forms at 1024 bytes. Malformed
percent encoding/UTF-8, unknown form fields, duplicate parameters and ambiguous
target cookies fail closed. Only application/x-www-form-urlencoded, optionally
charset=utf-8, is accepted for POST. Valid existing session -> login 409, not
silent identity replacement. Callback permits cross-site top-level GET; it does
not wrongly demand the application's Origin on the legitimate provider redirect.

Session/transaction cookie attributes are reused unchanged: HttpOnly, Lax, Path=/,
no Domain, Secure under HTTPS; explicit literal-loopback HTTP names otherwise.
No Domain or chunking. The callback never deletes the transaction cookie: a delayed
deletion could erase a newer flow's binding. Server tombstones prevent replay;
the cookie expires naturally. Logout deletes only the local session cookie.

All responses have no-store, no-referrer, nosniff and a fresh server request ID.
Confirmation HTML additionally has a restrictive CSP. Controllers emit no logs
and do not project provider tokens, identity claims or untrusted error descriptions.
Framework/access logging is a separate activation gate described below.
Hidden CSRF material is intentionally available to the same-origin form, not a
serialized session or provider credential.

Errors are fixed JSON `{error:{code,message},request_id}`. Statuses: 400 malformed
request/correlation; 403 Origin/CSRF; 405 method with correct Allow; 409 active
session; 413 form size; 415 content type; 502 unacceptable provider response;
503 unavailable owner/capacity; 504 timeout; 500 unexpected internal/configuration
failure. No Bearer challenge: these are browser/OIDC controllers, not API token
endpoints. Unexpected trusted-adapter errors remain 500, with no raw cause projected.
Correlated provider error terminally cancels and redirects to fixed /auth/login.

## Transport and resource bounds

Allow only exact configured token POST and JWKS GET. Redirects are prohibited.
Five-second operation and ten-second overall timers are enforced with cancellation
and promise races. Response Content-Length and streamed bytes are limited to
65536. The total deadline includes asynchronous signature processing. Tests
exercise real crypto with a delayed result, not an always-accepting verifier.

Response cleanup requests cancellation exactly once through the acquired reader,
or directly through the response body when headers cause rejection before a reader
exists. A response arriving after its operation deadline is cancelled without
being drained. Synchronous/asynchronous cancellation failures cannot replace the
original sanitized response. Cancellation is best effort: a broken or uncooperative
transport/stream cannot be forced to release external resources by these helpers.
The 65536-byte limit applies to the serialized response body; valid JSON plus
trailing whitespace is included in that budget. Qualification closure evidence
is appended to the [3D.2c baseline](../engineering-log/MILESTONE_3D2C_BASELINE.md).

No automatic uncertain exchange retry. At most four in-flight exchanges per owner;
overflow rejects without consuming its transaction. The accepted store still has
128 entries including tombstones and 300-second monotonic TTL. Timers depend on a
responsive event loop, not a hard-real-time production SLA. Actual resource
cancellation requires an injected transport honoring AbortSignal; even an ignoring
test transport cannot cause a late HTTP success. Incoming slow-body/connection
limits and edge rate limiting still need a reviewed real-server policy.

## Explicit local Next request bridge and ownership gate

Next 16.5.0 dev/start reconstructed request.url with localhost while the bound
address and Host were 127.0.0.1. The strict controller correctly rejected that
mismatch. `canonicalLocalNextRequest(request,context)` is an optional, explicit
bridge for this observed local profile only: require literal-loopback HTTP config,
exact configured Host/port, and either the configured URL origin or exactly that
localhost representation. Rebuild from configured origin, preserving path/query,
headers/body/signal. Do not select origin from Host or forwarded headers. HTTPS
cannot silently opt into it. The ordinary handler target and POST Origin/CSRF
checks still run. New focused tests and a Host-guard mutation protect this boundary.

Disposable single-catch-all probes demonstrated same owner/PID for initiation and
callback in both dev and production-start, one concurrent winner, replay rejection
and invalidation after process restart. The actual repository has **no** catch-all,
singleton, registration hook or auth Route Handler. These observations do not prove
cross-route-bundle, hot-reload, worker, horizontal or serverless sharing. A later
approved adapter must preserve demonstrated ownership or stop for shared-store review.

**Additional activation blocker:** default Next development request logging included
synthetic callback code/state values in the probe. Persisted logs were sanitized.
Review suppression/redaction of application/proxy/framework access logs before real
provider traffic; quiet controller code alone is insufficient. No real credentials
or provider traffic were used. Production-start probe logs had no observed matches;
this is not a guarantee for other hosts/proxies/configurations.

## Limits and subsequent review

One outstanding browser binding remains a limitation, not multi-tab latest-wins
semantics. Older copied bindings may still correlate pending old records. Overlapping
auth/logout responses are unsupported. Logout does not revoke copied sessions,
end provider SSO or fence every in-flight callback; tests explicitly retain those
limits. No refresh, UserInfo, API forwarding, accounts, ownership or business scope
grant. Existing synthetic API routes remain unauthenticated and local-only.

Real browser/Keycloak/TLS/client configuration, provider key rotation, robust
deployment ownership and logging/slow-client policies need later authorization
and evidence. All 17 OPEN identifiers and historical audit closures remain intact.
Do not call the whole route checkpoint or production identity complete. Independent
review and subsequent owner authorization are required before real route wiring.
