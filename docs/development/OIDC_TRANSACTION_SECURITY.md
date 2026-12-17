# Offline OIDC transaction security - Milestone 3D.2b

Recorded: 2026-12-16. Status: implemented primitives; verification and independent
review are recorded separately in the [3D.2b baseline](../engineering-log/MILESTONE_3D2B_BASELINE.md).
Authority is the owner's explicit 3D.2b implementation task, the
[Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md)
and [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md).
Historical 3C restrictions do not override this later, bounded authorization.

## Scope and public/private interfaces

All interfaces below are **server-private**, not HTTP endpoints or browser props.
There is no login, callback, logout, discovery, token exchange or ID-token parser.
Passing correlation does not authenticate a person, create an account or issue
an application session. The accepted [identity-only session contract](BFF_SESSION_FOUNDATION.md)
and [FastAPI access-token boundary](API_IDENTITY_BOUNDARY.md) are unchanged.

- [Transaction store](../../apps/web/src/lib/auth/transaction-store.server.ts):
  `createTransactionContext(unknown)` validates and freezes trusted configuration.
  `createTransactionStore(clock)` creates an explicitly owned process-local store.
- [Transaction manager](../../apps/web/src/lib/auth/transactions.server.ts):
  `createTransactionManager(context, store)` injects that store; no singleton or
  default clock. `begin()` creates a transaction. `consume({state,browserBinding})`
  returns its private exchange context once. `cancel` terminally discards a flow.
  `derivePkceChallenge` and `assertTransactionNonce` expose bounded pure operations.
- [Cookie metadata](../../apps/web/src/lib/auth/transaction-cookies.server.ts):
  `transactionCookiePolicy`, `transactionCookieAttributes(context,binding)` and
  `transactionCookieDeletion` return metadata only; never read/write a cookie jar.

The store exposes `put`, `consume`, `cancel`, `sweep`, `close`, `inspect` and
`statistics`. Direct store writers/adapters are trusted server infrastructure,
not browser-extensible plugins. `inspect`/`statistics` contain no private fields;
they describe retained records, not an authoritative readiness/authentication check.
They do not sweep or read the clock, so an idle expired record may still appear
pending diagnostically until a security operation or sweep removes it.

## Trusted profile and bounded inputs

Exactly five context fields are required: `origin`, `issuer`, `clientId`,
`redirectUri`, `deploymentProfile`. No secret or session-key field is accepted.
The factory copies/freezes inputs and never reads environment files or keys.

- URLs: bounded printable ASCII (maximum 2048 characters), canonical absolute
  form, no userinfo, port zero, query or fragment (including empty delimiters).
- Origin: exact origin without trailing slash/path. Redirect: exact canonical
  URL on that origin. No prefix matching, normalization or request-host derivation.
- Client ID: 1-255 printable non-space ASCII characters.
- HTTPS profile requires HTTPS URLs. Explicit local-loopback-http requires HTTP
  application origin on literal 127.0.0.1 or [::1]; an HTTP issuer must also be
  literal loopback. HTTPS issuers remain allowed. No localhost/DNS inference.

At direct consumption, bounded context scalars are compared independently with
the already validated stored profile. They are not normalized or substituted.
This permits isolated tests of every origin/issuer/client/redirect/profile
comparison without an unrelated configuration failure masking that comparison.

Manager receipts contain exactly state and browserBinding. Both must encode
exactly 32 bytes in canonical unpadded base64url (43 ASCII characters). Digests
are SHA-256 hex (64 characters), with strict bounds before store operations.
Direct candidates additionally require exactly nonce, codeVerifier and
codeChallenge; no account, provider token, authorization code or extra field.

## Generation and retained secrets

Each begin attempt calls Node crypto.randomBytes(32) independently four times:
state, nonce, verifier and browser binding. No Math.random, UUID substitution,
session-key derivation, session CSRF reuse or deterministic entropy fallback.
Generation failure is sanitized and cannot insert a partial record.

PKCE is S256 only: base64url(SHA-256(ASCII(verifier))), without padding. The
generic derivation helper accepts the RFC's 43-128 unreserved ASCII characters;
this manager always issues a 43-character canonical base64url verifier.
The published [RFC 7636 Appendix B](https://www.rfc-editor.org/rfc/rfc7636.html#appendix-B)
vector is covered by the offline tests.

`begin` returns state, nonce, codeChallenge, codeChallengeMethod=S256,
browserBinding and immutable context. A future adapter may put state/nonce/
challenge in the authorization request and the binding in its dedicated cookie.
It must not serialize this entire object as a browser response or log it.
The verifier is retained only in server memory until consume/cancel/expiry/close.
The store indexes state by digest and retains only a digest of the browser binding.
Matching binding digests and nonce bytes use fixed-length timing-safe comparison;
this does not make the entire lookup/error path constant-time.

Successful consumption returns frozen nonce, codeVerifier, codeChallenge and
context to one trusted server caller. The caller must protect that context.
No code here independently verifies provider identity or permits token use.

## Clock, atomicity and terminal state

The injected clock returns nonnegative safe integer **monotonic milliseconds**.
There is no implicit Date.now/performance.now fallback. It is evaluated only
during operations, not factory construction/import. Invalid, throwing, backward
or overflow-prone readings fail closed without releasing context. Previously
observed time is a floor, not a renewal of existing deadlines.

The fixed deadline is allocation time + **300,000 ms**. Reject at equality;
there is zero tolerance and no sliding renewal. This TTL is separate from the
300-second browser session and the API's maximum 30-second clock allowance.

`pending -> consumed` or `pending -> cancelled` is a single synchronous critical
section, with no await between correlation/expiry checks and the terminal write.
Only callers sharing **this exact store instance/event loop** have this guarantee.
Private fields are removed from retained terminal entries. Tombstones count
toward capacity and stay until the original deadline; no restoration API exists.
Malformed/mismatched state, binding or context does not consume the target or
another valid record. An expired matched record is removed and rejected.

After consumption, even a failed or uncertain downstream exchange must start a
fresh transaction, not restore/retry this context. A future correlated provider
error may use cancel; unrelated callbacks must not cancel a valid flow.

`assertTransactionNonce(expected,received)` checks canonical 32-byte values and
equality only. A future OIDC library must first validate the ID token's signature,
issuer, client/audience, time and purpose. Never accept an unverified claim just
because this helper matches it. No ID-token validation is implemented here.

## Capacity, sweeping and shutdown

Maximum capacity is **128 total entries**, including pending records and retained
tombstones. Before insertion, an expiration sweep visits at most 128 entries.
At capacity, reject new allocation; do not evict live flows. State collisions do
not overwrite records. The manager makes at most three attempts (12 random-value
generations), then rejects. A tombstone also blocks state reuse until expiry.

Explicit sweep removes expired pending and terminal records. Close clears all
entries and permanently rejects further store operations. A newly created store
cannot recover prior transactions. There is no persistence, timer or network.
Idle expired references may remain until sweep/next allocation/close, but cannot
be consumed past deadline. Discarding references is **not JavaScript memory erasure**.

## Cookie metadata and browser-flow limitation

HTTPS: `__Host-tc_oidc_transaction`, Secure. Explicit local HTTP:
`tc_oidc_transaction_local`, without Secure. Both are HttpOnly, SameSite=Lax,
Path=/, no Domain. Creation value is only the opaque 43-character binding, with
Max-Age=300, intended for immediate fresh-flow issuance. Server expiry remains
authoritative even if a cookie is retained longer. Deletion matches name/path/
security attributes and uses Max-Age=0 and epoch Expires; it has no cookie value.

The future browser adapter replaces this fixed-name cookie on a newer flow.
The newer binding cannot consume the older state. This is not multi-tab-flow
support or server-side proof of browser uniqueness. An older server record is
not automatically revoked by metadata construction; a copied matching old
binding can still correlate that old pending record before expiry. Browser
compromise/copying is outside this local binding guarantee.

There is **no automatic deletion behavior**. A future adapter must correlate the
flow before deleting its cookie and test response races so an old callback cannot
erase an unrelated newer binding. Host-only cookies are not port-isolated.
Real delivery, login CSRF/origin enforcement and browser race behavior remain
later checkpoint work; SameSite=Lax anticipates a reviewed top-level GET callback.

## Failure contracts and remaining gates

Expected transaction rejection: fixed `Transaction rejected.` with bounded
internal reason invalid_transaction/expired/replayed/capacity/collision/closed.
Configuration, clock and generation failures have separate fixed messages.
No HTTP statuses/envelopes are defined here. Injected-adapter programming failures
remain internal errors for later sanitized handler projection, not invalid login.
No tokens, binding values, nonce, verifier, private records or raw library errors
are logged or included in the fixed exceptions.

All modules use the real server-only marker and are inert on import. Existing
dependencies suffice; no manifest/lock changes. The Node test harness uses real
cryptographic functions, controlled clocks, isolated invalid conditions and
disposable mutation copies. See the baseline for actual executed counts/failures.

3D.2c still needs separately authorized routes, strict response parsing,
trusted metadata/endpoints, client authentication, transport bounds, OIDC library
selection and ID-token verification. Access-token retention requires separate
approval and must not alter version-1 identity-only sessions silently. No store
singleton is presumed shared by Next.js route bundles/hot reload/workers; prove
runtime ownership or approve a shared-store adapter before route deployment.
Accounts/ownership remain 3E and real-provider/browser acceptance remains 3F.
All 17 OPEN identifiers and historical evidence remain. No production readiness.
