# Local authentication route integration

Recorded 2026-12-19. **Implemented and verified with synthetic loopback HTTP
fixtures, not real Keycloak/browser interoperability or production authentication.**
The owner's route-integration task supersedes the earlier activation hold only
within the verified local profile. Historical checkpoint records remain unchanged.

Authority/context: [Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md),
[accepted offline protocol/controller contract](OIDC_AUTHENTICATION_ROUTES.md),
[integration evidence](../engineering-log/MILESTONE_3D2C_ROUTE_INTEGRATION_BASELINE.md).

## Explicit supported profile

One directly accessed, loopback-bound Next.js Node server, one catch-all route
bundle, one owner in that serving process. Verified launch forms use the pinned
Node 26.14.0/npm 11.21.3 and Next 16.5.0 CLI:

```text
next dev --hostname 127.0.0.1 --port <approved-local-port>
next build
next start --hostname 127.0.0.1 --port <approved-local-port>
```

The existing workspace dev/start scripts already bind 127.0.0.1. Do not expose
this profile on all interfaces or through a reverse proxy. A production-mode
local start is not approval for production deployment. Build workers do not
demonstrate request-serving owner sharing.

The adapter accepts only the explicit literal-loopback HTTP transport profile.
IPv4 loopback was actually exercised; IPv6 configuration remains unverified.
HTTPS/real-browser cookie transport and production topology need later review.
No cluster, replicas, PM2, serverless or horizontal scaling is supported. Known
worker/cloud environment markers are rejected; their absence cannot prove an
arbitrary launcher is single-process. The operator must retain the measured
direct-CLI topology, not rely on sticky routing or an unverified module singleton.

## Trusted configuration and ownership

[The entry module](../../apps/web/src/lib/auth/local-route-entry.server.ts) reads
only `TC_AUTH_LOCAL_CONFIGURATION`, at request time, never at module import.
Missing/invalid configuration fails closed with sanitized 503 and no session.
No private file loading, automatic key generation, provider discovery or fallback.
Do not put this value in NEXT_PUBLIC variables, command-line arguments, source,
logs or a committed environment file. Configuration/provider activation is not
performed by this task.

The value is a maximum-16384-byte JSON object with exactly:

| Field | Contract |
| --- | --- |
| profile | `local-single-owner` |
| origin | Exact literal-loopback HTTP origin, including the approved port |
| issuer/clientId | Explicit trusted provider/client identity |
| clientSecret | Dedicated confidential-client secret, server-only |
| sessionKey | Dedicated canonical unpadded base64url encoding of 32 random bytes |
| metadata | Exact reviewed metadata object from the accepted OIDC contract |

The configured callback is derived as origin + `/auth/callback`, never from
Host/forwarded headers. Existing metadata validation, RS256, confidential Basic
client authentication and all protocol checks remain unchanged. The dedicated
session key is not a transaction secret. Native transport uses no-store fetch;
accepted bounded response/timeout handling remains in the OIDC adapter.

[The local adapter](../../apps/web/src/lib/auth/local-route-adapter.server.ts)
synchronously constructs one accepted runtime before awaiting request handling.
A process-global, versioned Symbol registry retains that explicit owner across
module duplication in the same process; it does not coordinate other processes.
The selected topology was tested, not inferred from the registry.

Every request compares the trusted configuration's SHA-256 fingerprint. An
observed change (including JSON whitespace/key order), removal or unsupported
launch profile closes the runtime and permanently poisons that adapter. Restoring
the old value cannot reopen it. Restart deliberately discards pending transactions.
Changes are observed on requests, not by a filesystem watcher or global revocation
service. Do not use configuration changes as immediate copied-session revocation.

## Route and cookie boundary

[One Node catch-all route](../../apps/web/src/app/auth/[action]/route.ts) delegates
to the accepted controllers through the local request-origin bridge. No business
API forwarding, account bootstrap or ownership behavior is added.

| Route | Methods / behavior |
| --- | --- |
| /auth/login | GET read-only confirmation; same-origin POST begins authorization |
| /auth/callback | GET correlates and consumes, then exchanges/verifies and issues the existing session |
| /auth/logout | GET confirmation/CSRF; same-origin POST deletes the local session cookie |

Unsupported methods retain the controllers' 405/Allow/no-store contracts. Unknown
actions return fixed 404; unavailable local configuration/owner returns fixed 503.
The bridge and last-resort adapter errors are sanitized, without rethrowing URLs,
cookies or provider exceptions into Next error logging. Safe diagnostics contain
only a fixed event and generated request ID, not raw errors/configuration.

State, nonce, S256, pre-exchange one-time consumption and mandatory ID-token
signature/claim validation are unchanged. Sessions remain identity-only dir/A256GCM
JWE, 300 seconds absolute, 3800-byte value budget, no clock-tolerance extension,
refresh or retained provider token. Local cookies remain HttpOnly, SameSite=Lax,
Path=/, no Domain, with the explicit HTTP-only local cookie names. They are not
Secure on this verified HTTP profile. Accepted HTTPS cookie policy is unchanged,
but this adapter does not claim to implement a verified HTTPS deployment.

Actual HTTP tests check matching deletion attributes, no cookie on failed
authentication, replay rejection, fixed redirects and no-store responses.
Host-only cookies are not port-isolated. Logout still does not revoke copied
encrypted cookies, terminate provider SSO or fence all overlapping callbacks.
The account page remains a static shell, not a persisted account or authorization UI.

## Logging policy and scope

[Next configuration](../../apps/web/next.config.ts) uses the documented
`logging.incomingRequests: false`. Disabling all development incoming-request
logging avoids encoded-path/query variants escaping a pathname exclusion.
Ordinary error logging remains enabled and was verified with a harmless error
fixture. [Official Next logging documentation](https://nextjs.org/docs/app/api-reference/config/next-config-js/logging)
and the installed 16.5.0 types/logger were checked; this option is development-only.

Native dev/start captures independently contained zero generated credential,
code/state/binding/session/CSRF canary matches. A negative control enabling
incoming logging exposed the harmless callback canary and was detected. All
persisted request logs are sanitized; ordinary-error fixture routes are not
present in repository source. Error-redaction tests use actual console formatting
so Error.message cannot be hidden by JSON.stringify.

This controls neither an unconfigured reverse proxy nor APM, external telemetry,
browser extensions or every possible framework failure. Those layers require
separate configuration, testing and authorization before any expanded deployment.

## Verification boundaries

The separate engineering record contains exact commands/counts and failures.
Tests use a new synthetic loopback provider with real RSA signatures and actual
code/client/redirect/PKCE checks. No real provider or database was contacted.
HTTP transaction expiry uses a documented clock hook in the disposable copy only;
no production route recognizes the fixture header. Normal source was restored
before final regressions/build. Local HTTP cookie headers are not a substitute
for real-browser SameSite/Secure enforcement or Keycloak interoperability.

No dependency version, accepted session/transaction primitive, FastAPI verifier,
migration, OPEN row or historical checkpoint baseline changed. Review independently
before Git staging; do not progress to 3D.2d or deploy from these results.

**Handoff qualification:** final comparison found missing files in an older external
independent-audit workspace, including audit reports, not merely disposable caches.
The repository-local historical records still match. See the integration baseline
for the unresolved preservation gap; do not infer complete historical preservation
from the passing current functional checks.
