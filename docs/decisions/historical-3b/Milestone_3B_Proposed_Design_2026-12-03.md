# Milestone 3B — Proposed Frontend and Identity Design

**Status: PROPOSED — Pending Owner Review.**

The assessment and design are complete. No implementation or repository changes were made. Every new provider choice, session policy, API change, schema change and checkpoint requirement below remains proposed.

## 1. Repository integrity and assessment status

| Check | Result |
|---|---|
| Repository | `AvaliVava/travel-concierge-ai` |
| Origin | `https://github.com/AvaliVava/travel-concierge-ai.git` |
| Branch | `main` |
| HEAD | `395b1d972813ea949c5dd4fd4f6a1d61577b4919` |
| Working tree | Clean |
| Staged files / conflicts | None |
| Source preservation | All 182 Git-visible file hashes match the interrupted assessment |
| Index preservation | Index bytes and recorded index entries match |

I resumed the completed requirements review and provider research. The unfinished work was the final recommendation: ownership alternatives, session/logout trade-offs, migration safety, contracts, security tests and checkpoints 3C–3G. Those are addressed below.

The governing requirement remains the `Foundation Specification` milestone gate: **“Users sign in and manage only permitted records.”** The exact meaning of “manage” still requires a bounded owner decision under OPEN-15.

### Existing implementation

| Boundary | Current state and reuse |
|---|---|
| `Customer frontend` | Directory placeholders; no functioning Next.js application or JavaScript packaging |
| `Admin frontend` | Placeholders; excluded from this proposal |
| `FastAPI service` | Application factory, lifecycle, request IDs, sanitized errors, health endpoints and synthetic draft routes |
| `Security boundary` | Placeholder; no authentication implementation or installed Python package mapping |
| `Trip domain` | Narrow draft contracts and label normalization; reusable with explicit ownership parameters |
| `Database` | Synchronous SQLAlchemy sessions, repository, PostgreSQL readiness, allocation safeguards and one migration |
| `Shared contracts` | Python configuration and response schemas; no TypeScript contracts |
| `Tests` | Existing offline, transaction, PostgreSQL and migration coverage; no functioning browser identity suite |

The reconciled `Milestone 2F report` records **194 offline passes and 28 fresh PostgreSQL passes**. These are historical results, not tests rerun during 3B. Its stale-lock negative checks remain **inconclusive**.

## 2. Proposed customer-facing scope

Milestone 3 should demonstrate:

- Sign in through one configured OIDC provider.
- Sign out, with its exact session-revocation limits documented.
- Display signed-in status and the internal account identifier.
- Create, list and view the current synthetic trip drafts.
- Enforce ownership independently in FastAPI, including direct API requests.
- Present explicit signed-out, expired-session, validation, forbidden, missing-record and service-unavailable states.

The proposed pages are sign-in, account, draft list, draft creation and draft detail.

**Excluded:** editing/deleting drafts, account linking, application-managed passwords, registration, social login, admin operations, family invitations, delegated access, payer authority, traveller details, actual itinerary planning, agents, suppliers, bookings and payments.

Create/list/view is a proposed interpretation of the Milestone 3 gate. It does not finalize the complete customer MVP.

## 3. OPEN decisions and alternatives

| Decision | Alternatives and consequences | Recommendation requiring approval |
|---|---|---|
| **OPEN-02 — Identity provider and permissions** | Keycloak offers local reproducibility but requires operating an identity service. Auth0 and Cognito reduce identity-server operations but require external configuration and commercial/account decisions. | Keycloak for local Milestone 3 verification; self-only ownership plus explicit API scopes. Keep production provider selection open. |
| **OPEN-14 — Packaging/build conventions** | Separate frontend manifests are simple initially but duplicate tooling as applications grow. npm workspaces add little configuration. pnpm offers workspace controls but introduces another tool policy. | Private root npm workspace containing only the customer frontend initially. Preserve Python uv/setuptools conventions; explicitly package the existing security boundary. Worker packaging remains unresolved. |
| **OPEN-15 — Customer MVP scope/metrics** | Full trip editing and customer profiles broaden product and schema decisions. Create/list/view provides a smaller identity-and-ownership demonstration. | Approve the bounded scope above and the acceptance gates below; leave broader MVP scope open. |
| **OPEN-16 — Expiry, invitations and payer authorization** | Short stateless sessions simplify infrastructure but cannot revoke a captured session immediately. Persistent sessions support revocation but require storage and lifecycle design. | Explicitly approve the proposed short-session limitation or select persistent sessions before implementation. Invitations and payer authority remain deferred. |

None of these entries is resolved by this assessment. OPEN-14 retains only its previously approved Python API/database decisions.

### Identity-provider comparison

| Factor | Keycloak | Auth0 | Amazon Cognito |
|---|---|---|---|
| Development reproducibility | Version-pinned local container and sanitized realm configuration are feasible | Requires a tenant and externally configured application/API | Requires AWS user pool, application configuration and region/account access |
| Security responsibility | Project operates server, configuration, upgrades and credentials | Managed service; application still owns callback, session, token and permission correctness | Managed service; application still owns token profile, policies and AWS configuration |
| Operational burden | Highest if self-hosted beyond development | Lower identity-server burden; tenant/configuration lifecycle remains | Lower identity-server burden; AWS integration and configuration remain |
| Cost considerations | Hosting, maintenance and operational effort | MAU/feature-plan pricing and possible add-ons | MAU/tier pricing; messaging and other usage can add charges |
| Testing | Local two-user scenarios and repeatable configuration | Tenant/network dependencies; configuration drift must be controlled | AWS/network dependencies; no local equivalent assumed |
| Future AWS fit | Deployable on AWS, but project operates it | Can integrate with an AWS-hosted application | Native AWS option |
| Proposed disposition | **Local development/acceptance default only** | Retain as managed-provider alternative | Reassess when AWS deployment requirements are approved |

These comparisons follow the providers’ [Keycloak Docker guidance](https://www.keycloak.org/getting-started/getting-started-docker), [Auth0 Next.js integration](https://auth0.com/docs/quickstart/webapp/nextjs), [Auth0 pricing](https://auth0.com/pricing), [Cognito overview](https://docs.aws.amazon.com/cognito/latest/developerguide/what-is-amazon-cognito.html) and [Cognito pricing](https://aws.amazon.com/cognito/pricing/). No account, price commitment or production suitability has been verified.

## 4. Frontend packaging and integration

### Proposed packaging

Use Next.js App Router, React and TypeScript within the existing `customer frontend boundary`.

- Add a private root JavaScript manifest with one explicit workspace member.
- Use one npm lockfile and reproducible `npm ci`.
- Leave the admin placeholder outside the workspace until it has authorized work.
- Avoid broad workspace globs that accidentally include Python packages.
- Add no Nx/Turborepo layer or shared TypeScript package at this stage.
- Keep uv and the Python lockfile independent.

[npm workspaces](https://docs.npmjs.com/cli/v11/using-npm/workspaces/) support this arrangement; [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/) rejects manifest/lock inconsistencies. [pnpm workspaces](https://pnpm.io/workspaces) remain a reasonable alternative if their additional conventions are preferred.

**Proposed runtime baseline:** Node.js 26 LTS. The [current Node release table](https://nodejs.org/en/about/previous-releases) identifies it as LTS. Exact compatible patches of Node, npm, Next.js, React, TypeScript and test tools must be recorded and verified at 3C; no compatibility installation was performed here.

### Python changes

Extend `the existing packaging configuration` with an explicit `travel_concierge_security` mapping to the existing `security boundary`.

Preserve the existing four package roots. Update installed-wheel verification deliberately; its current root and migration-asset expectations are explicit.

Proposed dependencies are:

- Node: `openid-client` for OIDC protocol handling and `jose` for authenticated session encryption.
- Python: `PyJWT[crypto]` for JWT verification; an explicitly declared runtime HTTP client for bounded JWKS retrieval.
- Testing: Vitest/Testing Library and Playwright.

This composition avoids implementing protocol or cryptographic primitives, but still leaves application session and CSRF policy to the project. Auth.js or a provider SDK is an alternative; it would require verifying compatible stable versions and configuring its defaults to the approved session policy. The [Next.js authentication guide](https://nextjs.org/docs/app/guides/authentication) recommends using authentication libraries.

### Integration boundaries

- Next.js handles browser interaction, OIDC transactions and its session.
- FastAPI independently verifies access tokens and enforces permissions.
- Domain services receive a trusted internal account ID, not browser-supplied ownership.
- Repositories perform ownership-filtered SQL.
- Next.js never connects directly to the business database.
- Frontend Route Handlers form a fixed BFF within the frontend deployment, not a fourth backend service.

Generate TypeScript contracts from a reviewed, deterministic OpenAPI export into the existing `frontend library area`. Python schemas remain authoritative. Export must work offline without database initialization.

## 5. Authentication and session architecture

### Authentication flow

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as Next.js frontend / BFF
    participant I as Approved OIDC provider
    participant A as FastAPI
    participant D as PostgreSQL

    B->>W: Same-origin sign-in POST + CSRF proof
    W-->>B: Redirect with state, nonce and PKCE challenge
    B->>I: Authenticate
    I-->>B: Registered callback with authorization code
    B->>W: Callback
    W->>I: Exchange code using PKCE and client authentication
    I-->>W: Tokens
    W->>W: Validate OIDC response and session size/expiry
    W->>A: Bootstrap account using access token
    A->>A: Independently verify token and scope
    A->>D: Resolve/create unique issuer-subject account
    D-->>A: Committed account
    A-->>W: Internal account ID
    W-->>B: Encrypted HttpOnly session cookie
    B->>W: Draft request + CSRF proof for writes
    W->>A: Fixed API request with bearer access token
    A->>D: Ownership-scoped operation
    A-->>W: Sanitized response and request ID
    W-->>B: UI response
```

Authorization Code with PKCE, transaction binding and protected redirects follow [OAuth security guidance](https://www.rfc-editor.org/rfc/rfc9700.html).

### Session alternatives

| Approach | Advantages | Costs and limitations |
|---|---|---|
| **Short encrypted cookie; no refresh — proposed default for local Milestone 3** | No session database, no frontend database credentials, bounded lifetime | Captured-cookie replay until expiry; cookie-size limit; frequent session renewal |
| Opaque ID backed by persistent server storage | Server-side session revocation; small cookie; supports longer controlled sessions | Requires an approved store, permissions, cleanup and availability design |
| Browser-held access tokens | Less BFF handling | Greater token exposure and browser/CORS responsibilities; not recommended here |

Encrypted-cookie and server-stored sessions are both recognized patterns. Encryption does not make a stolen cookie unusable. [Browser application guidance](https://www.rfc-editor.org/rfc/rfc10017.html) and [Auth.js session documentation](https://authjs.dev/concepts/session-strategies) describe these trade-offs.

### Proposed short-session policy

1. **Five-minute maximum access-token lifetime.** Session expiry cannot exceed token expiry. No sliding extension, refresh-token use or `offline_access` request. Any refresh token returned by the provider is discarded without logging or persistence.
2. Store the access token inside an authenticated encrypted cookie. It is inaccessible to browser JavaScript, but encrypted token material still resides in the browser.
3. Use separate high-entropy keys for application sessions and short-lived OIDC transactions. Validate encryption algorithm, purpose, origin and timestamps using a maintained JOSE library.
4. Session cookie: Secure, HttpOnly, Path `/`, no Domain, host-prefixed name and SameSite Strict. The temporary callback transaction cookie uses SameSite Lax for the registered top-level GET callback.
5. Maximum encoded session-cookie value: **3,800 bytes**. Reject oversized sessions before establishment. No truncation or improvised chunking; failure requires reviewing a supported alternative.
6. Bind each login transaction to state, nonce, PKCE and an allowlisted relative return destination. Clear transaction state on success and failure.
7. Protect login, logout and BFF writes with exact-origin checks and a session/transaction-bound CSRF token. Accept only intended methods and content types.
8. Authenticated responses and server-side fetches use `no-store`. Private pages must not remain accessible through stale browser or shared caches.

These numeric limits are proposed local engineering constraints, not measured production guarantees.

### Logout and replay

A same-origin, CSRF-protected logout POST clears the application cookie. A separate, state-bound provider logout redirect can also end the provider’s browser session.

For Keycloak, use a registered post-logout destination and `client_id`; avoid placing an ID token in the logout URL. Provider confirmation may be required without `id_token_hint`, as documented in [Keycloak logout behavior](https://www.keycloak.org/docs/latest/server_admin/index.html).

**Limitation requiring explicit approval:** clearing the browser cookie does not revoke a previously captured copy. Offline JWT verification also does not establish immediate token revocation. A copied session or bearer token can remain usable until its enforced expiry; proposed JWT clock allowance is at most 30 seconds.

If immediate rejection of a copied application session is required, choose persistent sessions before 3D. Persistent BFF sessions alone also do not revoke an independently stolen access token.

## 6. Independent FastAPI authentication and authorization

### Token policy

All customer API operations require bearer access tokens. Health endpoints remain public and expose minimal status.

The proposed local Keycloak profile requires:

- Exact configured issuer.
- Fixed permitted signing algorithm, initially RS256.
- Intended API audience and intended web-client authorized party.
- Nonempty subject, required expiry/issued-at, and bounded token lifetime.
- Provider-specific access-token type checks; ID tokens are rejected.
- Explicit operation scopes.
- Keys obtained only from the configured trusted JWKS endpoint.

Actual Keycloak token claims must be verified at 3F. A claim mismatch requires a design correction, not silently relaxed validation. Cognito, for example, distinguishes access-token `client_id` from ID-token `aud`; provider profiles must not be treated as interchangeable. [Cognito token-verification guidance](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html)

Proposed JWKS safeguards:

- Five-minute maximum cache freshness.
- Bounded response size and finite network timeouts.
- A 30-second refresh cooldown for unknown keys.
- No token-controlled `jku`, `x5u`, issuer discovery or redirects.
- No indefinite use of stale keys.
- Invalid tokens return 401; unavailable required verification keys return sanitized 503.

Authentication must establish identity before request-body/path validation. Permission checks must precede business-data access. Request identification surrounds authentication so failures retain the existing request-ID contract.

### Ownership flow

```mermaid
flowchart LR
    R[Bearer request] --> V[Verify issuer, signature, audience, expiry and scope]
    V --> P[Trusted issuer + subject]
    P --> A[Resolve active internal account]
    A --> S[Required operation permission]
    S --> Q[SQL filtered by internal account ID]
    Q --> O[Owned draft or permitted list]
    Q --> N[Same 404 for missing, foreign or unowned draft]

    U[Body owner ID / forged identity header] --> X[Rejected or ignored as authority]
```

UI visibility is not authorization. Direct requests encounter the same token, account, scope and SQL ownership checks.

The shared API database role can technically access multiple users’ rows. This proposal therefore claims application-enforced ownership, not PostgreSQL row-level security.

## 7. Proposed API contracts

Keep the current label normalization, three-field draft response and commit-before-success behavior.

| Operation | Permission | Proposed result |
|---|---|---|
| `POST /api/v1/accounts`, body `{}` | `account:bootstrap` | 201 when created, 200 when already bound; `{"id": UUID}` |
| `GET /api/v1/me` | `account:read` | 200, `{"id": UUID}` |
| `POST /api/v1/trips` | `trips:create` | Existing label-only body; 201 with `id`, `label`, `created_at` and existing API `Location` |
| `GET /api/v1/trips/{uuid}` | `trips:read` | Existing three-field response, restricted to owner |
| `GET /api/v1/trips?limit=20&offset=0` | `trips:read` | `{"items": [...], "next_offset": integer|null}` |

List rules:

- Limit 1–50; offset is a nonnegative integer.
- Ownership filtering occurs before pagination.
- Stable ordering: creation timestamp descending, UUID descending.
- Fetch one extra row to determine the next offset.
- No cross-user totals.
- Offset pagination is not a consistent snapshot under concurrent inserts; cursor pagination and large-volume optimization are deferred.

Bootstrap derives identity exclusively from the verified token. A unique issuer/subject constraint handles concurrent first sign-ins without creating duplicates. It must not overwrite or reactivate an existing disabled account.

### Error behavior

Retain the existing envelope:

`{"error":{"code":...,"message":...,"details":[...]},"request_id":...}`

| Condition | Response |
|---|---|
| Missing bearer token | 401 `unauthenticated` |
| Invalid/expired/wrong-purpose token | 401 `invalid_token` |
| Valid token with insufficient scope | 403 `forbidden` |
| Valid identity without a provisioned account | 403 `account_required`, except bootstrap |
| Disabled account | 403 `forbidden` |
| Missing, foreign-owned or legacy unowned draft | Identical 404 `not_found` |
| Invalid label/UUID/query or extra ownership fields | Sanitized 422 `validation_error` |
| Required authentication keys unavailable | 503 `auth_unavailable` |
| Database unavailable | Existing sanitized database failure contract |

Construct appropriate `WWW-Authenticate` headers and preserve only approved response headers. The `current error handler` needs explicit 401/403 support; it currently preserves only `Allow`.

Removing anonymous draft access is an intentional proposed contract change requiring approval.

### Browser integration

Use fixed same-origin BFF handlers for login, callback, logout, session status and draft operations. They may forward only known API paths and methods.

- Never accept arbitrary upstream URLs or identity headers.
- Never expose access tokens through session JSON.
- Rewrite the API draft `Location` to the corresponding BFF path.
- Treat API 401 as session expiration; avoid login loops on 403.
- Distinguish authentication outages from signed-out status.
- Never automatically retry an uncertain draft-creation write.

## 8. Database contract and migration safety

### Ownership alternatives

| Approach | Benefit | Consequence |
|---|---|---|
| **Separate ownership table — recommended proposal** | Leaves the existing draft table and legacy rows untouched; explicit one-owner binding | Additional join; database permits unbound drafts, so atomic application writes are essential |
| Nullable owner FK on the draft table | Fewer joins and simpler repository structure | Changes the draft schema; nullable legacy ownership still requires explicit exclusion |
| Required owner FK | Strong database-level ownership invariant | Cannot safely assign existing synthetic rows without a separate approved legacy-data policy |
| New parallel draft table | Separates historical and customer data | Duplicates the domain and migration surface prematurely |

The association approach is recommended for preservation and bounded scope, not because changing historical schema tests would be inherently wrong. New readiness and contract tests are required either way.

### Proposed additive schema

**`accounts`**

- UUID primary key, generated by the application.
- Required issuer, bounded to 512 characters.
- Required case-sensitive subject, bounded to 255 characters.
- Unique `(issuer, subject)`.
- Required `active` boolean, default true.
- Time-zone-aware creation timestamp, database default `CURRENT_TIMESTAMP`.
- Named nonempty constraints.
- No email, name, password or stored identity tokens.

Issuer is the exact configured trusted issuer; subject is not trimmed or case-folded. Identity is never linked by email. OIDC defines issuer and subject as the stable identity pair. [OIDC claim stability](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability)

**`trip_draft_ownership`**

- `trip_id`: UUID primary key and FK to the existing draft.
- `account_id`: required UUID FK to accounts.
- Restrictive deletion behavior.
- Index on `(account_id, trip_id)`.
- No transfer, sharing or claim endpoint.

This enforces at most one owner per draft. It does not enforce that every historical draft has an owner.

New customer draft creation inserts the draft and binding in one transaction. Ownership failure rolls back both.

### Forward migration policy

1. Append one reviewed revision after `20261201_0001`; retain one deterministic head.
2. Do not edit the accepted initial revision.
3. Add the account/ownership schema, constraints, indexes and explicit grants.
4. Perform no ownership backfill and no update/delete of legacy rows.
5. Keep unbound legacy rows inaccessible through customer routes.
6. Extend exact readiness validation to the new schema, head and required grants.
7. Run migrations only with the migration role, never at startup or readiness.

The API role receives only necessary SELECT/INSERT permissions on the new tables. No account administration, ownership updates, deletes, DDL or role-management authority is added.

### Development and test safety

Use newly allocated, explicitly owned targets for Milestone 3. Preserve the development database and every retained Milestone 2 allocation.

The allocation tooling needs a reviewed, versioned purpose policy distinguishing:

- Milestone 3 local UI use.
- Ordinary Milestone 3 integration tests.
- Historical migration round-trip tests.

Bind records to cluster identity, database OID, owner, marker and purpose. Old allocation records must remain unchanged and must not implicitly authorize new migrations. A name prefix alone never grants destructive authority.

### Downgrade and recovery

Proposed policy: **Milestone 3 production-style evolution is forward-only.** Its downgrade refuses before DDL.

Preserve historical Milestone 2 upgrade/downgrade coverage on a separate fresh database explicitly targeted at the historical revision. Do not downgrade an account-bearing database to satisfy an old test.

Required migration tests include:

- Empty target → new head.
- Historical revision with synthetic rows → new head, proving those rows unchanged and unowned.
- Repeat upgrade as a no-op.
- Drift and grant checks.
- Rejected downgrade leaving schema/data unchanged.

Recovery uses a reviewed forward correction. Reverting to the anonymous Milestone 2 API is unsafe for an identity-bearing target; readiness failure alone does not prevent requests from reaching old routes.

## 9. Configuration, secrets and local identity environment

Proposed private frontend settings include issuer, client identifier, client secret, API base URL, canonical origin, registered redirects and separate session/transaction encryption keys.

FastAPI has separate verification configuration and does not need the frontend’s OIDC client secret.

- Keep secrets out of browser bundles and `NEXT_PUBLIC_*`.
- Use ignored local configuration and placeholder-only examples.
- Redact callback query strings, authorization headers, cookies and token responses.
- Preserve backend route-template logging; review frontend/server logging independently.
- Add no secrets to realm exports, fixtures, screenshots or browser traces.

Use local HTTPS for frontend cookie verification, with task-local certificates and browser-specific test trust. Do not change global trust or disable TLS verification globally.

If authorized at 3F, Keycloak uses a distinct Compose project and new storage, with loopback-only exposure, pinned image digest and synthetic users. It does not reuse or reconfigure the existing PostgreSQL volume. Local development mode is not a production deployment design.

## 10. Proposed checkpoints 3C–3G

Each checkpoint requires its own authorization and independent review. Acceptance of this design does not automatically authorize resource creation.

### 3C — Packaging and frontend foundation

**Owned areas:** root packaging; `customer frontend`; `security package boundary`; `package verification utilities`.

**Acceptance criteria**

- **C1:** Exact supported versions recorded; one JavaScript lockfile; reproducible clean installation.
- **C2:** Type checking, linting, unit checks and production build pass without live identity/database services.
- **C3:** Existing Python packaging remains valid; the explicit security root imports from editable and wheel installations outside the checkout.
- **C4:** No secrets in browser output; imports/builds initiate no unexpected external connections.

**Stop conditions:** incompatible stable dependencies, implicit Python package discovery, unapproved tooling or secret-bearing bundles.

### 3D — Authentication boundaries and session protocol

**Owned areas:** frontend authentication/session handlers; `API lifecycle and dependencies`; `security boundary`; `shared configuration/contracts`; offline security tests.

**Acceptance criteria**

- **D1:** Signed-token tests prove issuer/audience/type/algorithm/expiry/scope rejection.
- **D2:** OIDC state, nonce, PKCE, redirects, cookie expiry, tampering and CSRF tests pass.
- **D3:** Authentication failures preserve sanitized envelopes, request IDs and challenge headers.
- **D4:** Key retrieval, cache expiry and outage handling are bounded and fail closed.
- **D5:** Copied-cookie/logout behavior is tested against the explicitly accepted limitation.

Use generated ephemeral test keys and controlled protocol doubles. This checkpoint does not claim real-provider sign-in. Account-bootstrap integration remains incomplete until 3E.

**Stop conditions:** unaccepted replay policy, cookie overflow, token exposure or need for an unapproved session store.

### 3E — Accounts, ownership and schema evolution

**Owned areas:** `database models/repositories/migrations`; `trip domain`; `API routes`; allocation guards and PostgreSQL tests.

**Acceptance criteria**

- **E1:** One forward migration head; packaged assets resolvable outside checkout.
- **E2:** Account uniqueness and concurrent bootstrap work without identity reassignment.
- **E3:** Draft plus ownership commit atomically; injected failures leave neither record.
- **E4:** Direct API create/list/get enforce ownership; foreign and unowned drafts return the same 404.
- **E5:** Legacy synthetic rows remain byte-for-byte equivalent in their persisted fields.
- **E6:** Exact schema/readiness/grant checks reject missing or unsupported state.
- **E7:** Fresh target identities are recorded; prior resources remain unchanged.

Preserve meaningful Milestone 2 transaction and failure coverage. Update anonymous-access and schema assertions only as approved contract changes.

**Stop conditions:** ownership/resource mismatch, historical migration edits, altered legacy rows or excessive runtime grants.

### 3F — Real OIDC and two-user browser acceptance

**Owned areas:** isolated identity configuration under `Docker infrastructure`; frontend pages/BFF; `browser and security tests`.

**Acceptance criteria**

- **F1:** Approved local provider configuration is reproducible with two synthetic users.
- **F2:** Real authorization-code flow, access-token profile and API audience are verified.
- **F3:** Both users create/list/view their own drafts.
- **F4:** Cross-user browser and direct API access fail.
- **F5:** Expiry, logout, provider cancellation/outage and database outage produce defined UI states.
- **F6:** Actual tokens fit the cookie budget; no credentials/tokens appear in browser storage, logs or reports.
- **F7:** Secure-cookie, callback and no-cache behavior work in a real browser.

Playwright should cover complete flows and async server components; this aligns with [Next.js testing guidance](https://nextjs.org/docs/app/guides/testing).

**Stop conditions:** actual provider claims contradict the reviewed profile, unsafe local TLS workarounds or interference with existing resources.

### 3G — Combined verification and review readiness

**Owned areas:** verification tooling, tests and current engineering documentation.

**Acceptance criteria**

- **G1:** Complete offline, PostgreSQL and real-browser suites pass; required live tests fail clearly when unavailable.
- **G2:** Two independently allocated live runs use documented normal/changed orders and show no row/session/connection leakage.
- **G3:** Editable/wheel packaging, migration assets, JavaScript build, contract generation, lock consistency and dependency checks pass.
- **G4:** Preservation, credential scan, foundation checks, change inventory and independent-review materials are complete.

Retain test allocations for review; no automatic deletion. Record exact commands, counts, versions, failures and limitations.

The historical stale-lock negative check must remain inconclusive until a valid new check is executed and evidenced.

## 11. Threat model and negative-test matrix

Trust boundaries are browser → frontend, frontend → provider/API, API → database, and migration tooling → allocated database. Browser input, labels, headers and externally received tokens are untrusted.

| Threat or failure | Required negative test/result |
|---|---|
| Forged, expired, wrong-issuer/audience or ID token | 401; no business-data access |
| Algorithm confusion or token-controlled key URL | Rejected; no attacker-selected outbound request |
| Unknown key / unavailable JWKS | Bounded refresh; 401 or 503 according to cause; no bypass |
| Cross-user UUID guessing | Same 404 as missing record |
| Cross-user list leakage | Every returned item belongs to the verified account |
| Owner-field mass assignment | Extra ownership fields rejected; no reassignment |
| Bootstrap race or disabled account | One binding; no automatic reactivation |
| Login/logout/write CSRF | Rejected; no account or draft mutation |
| State, nonce, PKCE or callback replay | Rejected; transaction state cleared |
| Open redirect / encoded hostile destination | Rejected; fixed approved destination |
| Cookie tampering, expiry or overflow | No established/accepted session |
| Captured cookie after logout | Document measured remaining validity; do not label immediate revocation as passed |
| SQL-like or HTML label | Stored literally, rendered as escaped text |
| XSS | No JavaScript-readable token; acknowledge that XSS can still issue authenticated requests |
| Cross-user server/CDN/browser cache | No private response reuse across identities |
| Failure between draft and ownership writes | Independent connection proves rollback; next request succeeds |
| Wrong database/allocation purpose | Refused before DDL |
| Import/offline collection | No live credentials, database initialization or network dependency |
| Logs, build output and browser artifacts | No secrets, authorization codes, tokens or connection URLs |

These are proposed tests, not results obtained during 3B.

## 12. Documentation reconciliation and approval gates

Minimal future status reconciliation is needed in:

- `README`
- `Agent instructions`
- `Contributing guidance`
- `System overview`
- `Known limitations`
- `Local setup`

Also add narrowly dated supersession/status notes where necessary in `ADR-0002`, the `Milestone 2 specification` and the `2F report`. Preserve historical evidence and the original 26-criterion matrix.

### Exact decisions requiring owner approval

1. Create/list/view as the bounded customer-facing milestone scope.
2. Local Keycloak selection while leaving the production provider unresolved.
3. npm workspace, Node baseline, proposed libraries and Python security-package mapping.
4. Short encrypted sessions with no refresh and bounded logout replay, **or persistent sessions instead**.
5. The account model, scopes, bootstrap behavior and removal of anonymous API access.
6. The ownership association table and inaccessible, unchanged legacy rows.
7. Forward-only Milestone 3 migrations and new purpose-bound database targets.
8. Checkpoints 3C–3G, review gates and minimal documentation reconciliation.

Remaining implementation risks include dependency compatibility, real-provider claim configuration, cookie size, local HTTPS behavior, additional allocation guards and the existing locally specific PostgreSQL harness. None has been represented as verified.

## 13. Preservation and verification report

Current read-only checks:

| Check | Result |
|---|---|
| Foundation validator | Exit 0: 143 directories, 9 required documents, 571 Markdown links, 25 ignore protections |
| Limited credential-pattern scan | 182 Git-visible files, six pattern groups; validator passed |
| `git --no-optional-locks diff --check` | Exit 0 |
| `git status --short --untracked-files=all` | Empty |
| Source hashes | All 182 unchanged |
| Index bytes and entries | Unchanged |
| Branch / HEAD | Expected `main` and HEAD preserved |

The index comparison was verified using the original snapshot’s NUL-delimited serialization.

**Created: 0. Modified: 0. Deleted: 0.** No dependencies were installed, application tests run, identity accounts configured, database operations executed or Docker resources changed. No branch, staging, commit, push or PR operation occurred.

All 17 OPEN entries and the accepted Milestone 2 specification remain unchanged. This design is ready for independent review; implementation remains unauthorized.
