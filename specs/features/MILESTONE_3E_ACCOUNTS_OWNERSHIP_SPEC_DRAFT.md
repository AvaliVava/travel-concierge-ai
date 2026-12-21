# Milestone 3E: accounts, owned drafts and API credential handoff

**Status: Accepted design — owner approved 2026-12-21; implementation not started**

- Prepared: 2026-12-20.
- Source reconciliation: 2026-12-21; historical-source recovery does not approve
  contracts by itself. The subsequent explicit owner approval is recorded in section 1.4.
- Source baseline: `main` at `21a348ff314f5aca5d0cfce5092fd7ffb5601198`,
  following the owner's reported merge of PR #8 and verified local synchronization.
- Design branch: `docs/milestone-3e-account-ownership-contracts`.
- Current authority: record the owner's approval of the reconciled backend
  contract bundle, two-revision sequence and explicit browser-custody deferral.
  No application implementation, dependency change,
  database/provider operation, Git staging, commit or publication is authorized.
- The existing `_DRAFT.md` filename is retained to preserve references; this dated
  status records design acceptance, not implemented behavior, an ADR replacement
  or Milestone 3 completion. It assigns no scope to “3D.2d.”

## 1. Authority, recovered decisions and source reconciliation

Read with the [Foundation Specification](../../docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[AGENTS.md](../../AGENTS.md), [contribution rules](../../CONTRIBUTING.md),
[ADR-0001](../../docs/decisions/ADR-0001-monorepo-architecture.md),
[ADR-0002](../../docs/decisions/ADR-0002-python-api-database-conventions.md) and
[ADR-0003](../../docs/decisions/ADR-0003-frontend-and-local-identity-conventions.md).
Later explicit owner decisions take precedence over historical task restrictions.

### 1.1 Recovered approved direction

ADR-0003 establishes these decisions; this draft does not reopen them:

- FastAPI is the authoritative business API. Next.js must not access PostgreSQL
  directly or determine authority from browser-supplied identity/ownership.
- An account has an internal UUID and a unique trusted issuer/subject binding.
  No email linking, identity from request bodies, implicit account creation on
  reads, or automatic reactivation of disabled accounts.
- Keep `trip_drafts`' existing three fields and add separate account/ownership
  tables. Legacy drafts stay unchanged, unbound and inaccessible to customer flows.
- New draft and ownership creation are atomic; database queries filter ownership.
  Local customer operations are synthetic create/list/view, not edit/delete/claim.
- Schema evolution is forward-only and uses new, explicitly owned disposable
  targets. Preserve existing allocations and historical migration evidence.
- Keycloak is the accepted local direction, not a production-provider selection.
- Identity-only encrypted browser sessions remain short-lived, without automatic
  refresh. API access-token and browser-session lifetimes are separate policies.
- Accounts/ownership/migrations belong to 3E; real OIDC/browser acceptance to 3F;
  combined verification to 3G. Each implementation checkpoint needs authorization.

### 1.2 Verified recovered sources, not blanket approvals

The original [December 3 proposal](../../docs/decisions/historical-3b/Milestone_3B_Proposed_Design_2026-12-03.md)
and [December 4 addendum](../../docs/decisions/historical-3b/Milestone_3B_Final_Design_Addendum_2026-12-04.md)
are now retained byte-for-byte with their [source provenance](../../docs/decisions/historical-3b/SOURCE_PROVENANCE.json).
The previous unavailable-source statement and recovery blocker are superseded.
The package's six checksum entries passed; both loose recovered reports matched
their archive entries. Their historical proposal status is preserved.

ADR-0003's reference to an approved 3B report records bounded local direction,
not proof that every historical field, route or proposed test was individually
approved. Apply later explicit decisions and accepted scoped implementations
before historical proposals. Original raw-upload hashes in the provenance are
metadata: the earlier raw uploads/extraction process were not independently
verified. See [permanent continuity](../../docs/development/CODEX_PROJECT_CONTINUITY.md)
for the source hashes, approval hierarchy and reconciliation matrix.

### 1.3 Reconciled defaults — owner accepted 2026-12-21

The first draft proposed alternative routes, account fields and keyset pagination.
Those alternatives were not accepted. The reconciled defaults below favor original
3B contract details where no demonstrated requirement justifies changing them,
while retaining later accepted authentication contracts. The owner accepted this
bundle through the new decision in section 1.4, not through retroactive approval
or automatic reinstatement of the historical 3B proposals.

| Choice | Accepted default | Rationale / unselected alternatives |
| --- | --- | --- |
| Account routes/response | `POST /api/v1/accounts`, `GET /api/v1/me`, response `{id}` | Original 3B; smaller public response. Earlier `/account/bootstrap`, `/account` and response timestamp are unapproved alternatives. Bootstrap Location is `/api/v1/me`. |
| Disabled state | Required `active` boolean, default true | Original minimal representation; false always denies and is never reactivated by bootstrap. `disabled_at` adds an unrequested audit timestamp and remains an alternative. |
| Issuer/subject bounds | Issuer 512 characters, subject 255 | Original 3B; no established need for the draft's 2,048-character issuer alternative. Exact trusted identity and accepted subject validation remain unchanged. |
| Association | `trip_draft_ownership(trip_id, account_id)` | Original terminology; single-owner primary key and account/trip index. `trip_draft_id` is an unapproved naming alternative. |
| List | Offset, default limit 20, range 1–50; creation time/UUID descending | Original contract, bounded work and predictable recent-first order; no measured need for keyset pagination or maximum 100. Neither approach promises a concurrent snapshot. |
| New account failures | 403 `account_required` when unprovisioned; existing 403 `permission_denied` when disabled or scope is insufficient | Retains original domain distinction without replacing accepted authentication codes. Earlier self-account GET 404 remains an alternative. |
| Schema/implementation order | Backend-first; two sequential forward revisions with slice-specific readiness | Deliberate departure from original single-revision proposal to match independently bounded account-only then ownership work. A combined revision was considered but is not selected; both designs have one head. |
| Browser credential handoff | Explicitly defer during backend work; server-private custody is only a later candidate | Preserves identity-only sessions and avoids introducing sensitive state before its own review. No token-storage option is approved here. |

For mixed invalid-credentials/invalid-input requests, use framework-native
parsing plus the accepted FastAPI dependencies, not a new precedence middleware.
In particular, permit sanitized 422 for malformed JSON even without credentials;
with a well-formed, otherwise valid request, missing/invalid bearer gives 401,
insufficient scope gives 403, and authorized invalid fields give 422. No path may
reach protected data/use-case SQL without authority. These are accepted outcomes
to establish in future HTTP tests, not results already verified for these routes.
The original universal authentication-before-validation proposal is not proven
approved; stricter universal precedence would require separate review if wanted.

### 1.4 Owner approval record — 2026-12-21

The owner replied **“yes i approve”** to the recommendation to accept the reconciled
3E contract bundle, proceed backend-first through accounts then ownership with
two successive forward revisions, and explicitly defer browser token custody.
This records that scoped decision; it is not blanket approval of the historical
December 3 report, December 4 addendum or unselected alternatives.

- **Accepted design:** section 1.3 and the backend account/API/ownership, legacy
  preservation and migration contracts in sections 4–6; planned verification and
  original E1–E7 traceability in section 8. No future test is claimed executed.
- **Accepted sequence:** independently bounded account foundation first, then
  ownership enforcement. `H_accounts` and `H_ownership` remain symbolic labels;
  no migration ID has been allocated and no migration has been run.
- **Explicit deferral:** browser/API credential custody and its trusted identity
  binding require a separately reviewed design. No token store, session-payload
  change, forwarding or refresh behavior is selected or authorized.
- **Next execution gate:** separately authorize the backend account-foundation
  slice. This approval-record update does not begin implementation, change
  existing synthetic trip access, select live targets/evidence destinations,
  permit database/provider operations, select production identity or authorize
  any Git operation. Later slices retain their own authorization/review gates.
- **Decision input identity:** pre-approval reconciled specification SHA-256
  `945611d9253f972d67668af4967f43384f249ec7bf64f651302d6b2045efd019`.
  This identifies the reviewed input, not the current updated file's hash.

All 17 OPEN identifiers remain unchanged. Design acceptance is distinct from
implementation, independent verification, production readiness and Git publication.

## 2. Current implementation and the remaining gap

| Area | Observed source / recorded verification | Not established |
| --- | --- | --- |
| Frontend | Static pages plus local auth handlers; [3C record](../../docs/engineering-log/MILESTONE_3C_BASELINE.md) | Live account or owned-trip UI |
| API identity | [3D.1 contract](../../docs/development/API_IDENTITY_BOUNDARY.md): RS256, exact issuer/audience/client, scopes, typed principal and sanitized 401/403 | A principal is not an internal account; runtime API JWKS/rotation remains absent |
| BFF identity | [Session](../../docs/development/BFF_SESSION_FOUNDATION.md), [transactions](../../docs/development/OIDC_TRANSACTION_SECURITY.md), [OIDC controllers](../../docs/development/OIDC_AUTHENTICATION_ROUTES.md) and [local integration](../../docs/development/LOCAL_AUTH_ROUTE_INTEGRATION.md) | Real Keycloak/browser acceptance or business API forwarding |
| Business persistence | [Trip model](../../database/models/trips.py), [routes](../../services/api/app/api/v1/trips.py) and original migration | Account tables, ownership records or protected business routes |
| Current route evidence | [Merged integration record](../../docs/engineering-log/MILESTONE_3D2C_ROUTE_INTEGRATION_BASELINE.md) reports 389 server, 16 component and 353 Python passes, plus synthetic HTTP verification | These suites were not rerun for this design |

The existing BFF requests only `openid` and discards provider tokens. Its JWE
contains an identity reference, not an API bearer credential. FastAPI requires
its own verified bearer token and exact business permission. Forwarding an ID
token, decoded session claims, arbitrary account headers or a service token with
an untrusted subject would not satisfy that boundary.

**Accepted sequence:** prepare a separately authorized backend-first 3E slice using
synthetic signed bearer tokens in tests; do not make unresolved browser-token
custody a hidden dependency. Resolve browser handoff explicitly before connecting
the customer UI. Real provider/browser acceptance stays in 3F.

## 3. BFF-to-API handoff — deferred alternatives requiring later owner selection

| Option | Benefit | Cost / risk | Recommendation |
| --- | --- | --- | --- |
| Backend-first, no browser forwarding yet | Reuses the existing verifier; isolates account/ownership correctness without new token custody | Not an end-to-end customer release | Accepted sequence; account-foundation execution remains separately gated |
| Separate server-private, bounded access-token custody keyed by session ID | Keeps the version-1 identity-only JWE unchanged; tokens never enter browser cookies | New sensitive state, expiry/cleanup and same-owner availability obligations; restart loses custody | Preferred candidate for later local browser integration, **not selected or authorized** |
| New reviewed encrypted-session version containing an access token | Avoids a server-side token store | Changes the accepted payload; token size may exceed 3,800 bytes; copied-cookie replay and key-compromise consequences expand | Alternative only after explicit payload/budget approval; never silently add a version-1 field |
| Browser-managed bearer credentials | Can call the API directly | Changes the accepted BFF/HttpOnly boundary and increases browser exposure/CSRF-CORS design work | Not recommended; outside the existing approved direction |

No option may add refresh tokens, automatic refresh, token exchange delegation,
custom BFF-issued identity assertions, or an alternative trusted issuer by default.
No Redis, shared store or production topology is selected by this draft.

### 3.1 Minimum contract if server-private custody is later approved

These are proposed adoption gates, not changes to the current implementation:

1. Obtain the provider token only through the accepted correlated code exchange.
   Do not accept a token supplied by a browser, URL, session payload or model.
2. Establish a trustworthy binding between the credential and the verified session
   issuer/subject/client. Merely decoding an access token is insufficient. A
   candidate is bounded, trusted-key verification using existing `jose`, matching
   the API's approved access-token profile, plus equality with the ID-token
   identity. Exact mechanism and cross-language contract tests require review.
   FastAPI must still independently verify every forwarded token.
3. Use only the exact reviewed API audience, authorized client and business scopes.
   Do not treat `openid`, Keycloak roles/groups, or a successful login as authority.
   Any change from the current `openid`-only request is an explicit contract change.
4. Keep credentials separate from the accepted JWE and transaction store. Bound
   capacity and lifetime before allocation; never evict an active credential
   silently to make a login succeed. Define limits and concurrency before coding.
5. Expire custody no later than the earlier of token expiry and browser-session
   expiry. No sliding renewal, refresh, or use of API clock allowance to prolong
   the browser session. Expiry requires reauthentication, not a fallback identity.
6. Bind lookups to a successfully opened session and its private session ID; reject
   absent/mismatched custody. New-cookie issuance and custody allocation must have
   explicit failure cleanup without restoring a consumed OIDC transaction.
7. Logout cleanup is scoped to the verified current session. Define overlapping
   callback/logout behavior rather than assuming a global revocation fence.
   Removing custody does not revoke a copied bearer token already outside the BFF.
8. Restart or configuration invalidation must fail closed. A copied JWE may remain
   cryptographically valid while its server credential is unavailable; it cannot
   gain API access through fallback. No cross-process guarantee follows.
9. Forward only allowlisted business methods/paths. Do not create an arbitrary
   URL proxy. Apply existing origin/CSRF, no-store and redaction requirements.

Adopting this option requires a separate reviewed change to the currently
token-discarding exchange boundary. Do not modify accepted controllers, session
code or introduce a token store as part of backend-first account work.

## 4. Accepted account and ownership persistence contract

**The reconciled names/fields below were accepted by the owner on 2026-12-21.**
Keep the existing UUID, normalized 1–120-character label, timezone-aware timestamp,
defaults and constraints in `public.trip_drafts` unchanged.

### 4.1 `public.accounts`

| Field | Accepted contract |
| --- | --- |
| `id` | UUID primary key, generated by trusted application code |
| `issuer` | Required exact trusted issuer; maximum 512 characters |
| `subject` | Required exact provider subject, maximum 255 printable non-space ASCII characters, consistent with the accepted verifier |
| `created_at` | Required timezone-aware timestamp, database `CURRENT_TIMESTAMP` default |
| `active` | Required boolean, database default true; false means disabled |

Require a named unique constraint on `(issuer, subject)`, with deterministic
case-sensitive comparison. Never lowercase, trim, email-link or normalize an
already verified identity into another account. No names, email, passwords,
provider tokens, traveller records or family roles are added. The issuer limit,
disabled-state representation and bounds are accepted local design choices. Require named
nonempty issuer/subject constraints. Use the existing deterministic naming
conventions; helper/constraint names are routine engineering details, not new
product decisions. Choose deterministic case-sensitive comparison consistent
with the accepted identity invariant.

Bootstrap takes identity only from `VerifiedPrincipal`, requires
`account:bootstrap`, and creates an account only on that explicit operation.
Repeat bootstrap returns the same active account. A disabled row is denied, not
updated/reactivated. Database uniqueness, not a pre-insert existence check alone,
must serialize duplicate-identity races. Specify and test the insert-conflict/read
path using the accepted PostgreSQL transaction model; no arbitrary write retry
after an uncertain commit. Commit must complete before reporting creation.

### 4.2 `public.trip_draft_ownership`

| Field | Accepted contract |
| --- | --- |
| `trip_id` | UUID primary key and foreign key to `trip_drafts.id` |
| `account_id` | Required UUID foreign key to `accounts.id` |

Use restrictive foreign keys, not cascading deletion. One draft has at most one
owner. Require an index on `(account_id, trip_id)` for account-filtered listing. No ownership transfer,
shared ownership, invitation, claim, update or delete API is introduced.

The server supplies `account_id` from the active account resolved using the
verified issuer/subject. Ignore no client ownership field: reject such fields as
invalid input instead. Insert the draft and association in one explicit database
transaction; repositories flush but do not commit. A missing/failed association
must roll back the new draft. Return the existing explicit trip response only
after commit, never a lazy ORM object.

**Accepted transaction owner:** for bootstrap, account reads and owned-trip
operations, authentication/scope dependencies perform no SQL. The session
dependency yields a fresh session without an account lookup or transaction begin.
The API use case opens exactly one explicit `session.begin()` before its first
database operation. Resolve the account and check its active state inside that
transaction, then perform the authorized read or draft/association writes there.
Do not query the account in a dependency before the handler begins its transaction,
or start a second outer transaction after a lookup has already begun session work.

Repositories neither begin nor commit the outer transaction. Build explicit
response data inside the use case and return only after its transaction context
exits successfully. Failure rolls back that transaction; dependency cleanup only
rolls back any remaining work and closes the session. Duplicate-bootstrap handling
must stay within this ownership model and must not continue an aborted transaction
or introduce a second commit owner. This clarifies, rather than replaces, ADR-0002.

Use SQL ownership filters for read/list, not a UI-only check or loading an arbitrary
draft before deciding to hide it. Application-enforced authorization is selected;
no RLS or external policy engine is introduced. Database grants alone cannot
enforce per-user ownership when all API requests share one runtime role.

### 4.3 Legacy and disabled-account rules

- Do not backfill, assign, claim, delete or edit any existing synthetic draft.
- Legacy rows have no association and are excluded from customer detail/list.
- Resolve an active account on each protected operation. A stored account ID or
  an earlier successful bootstrap is not continuing authority for a disabled row.
- A valid session, valid signature or adequate scope does not grant another
  account's draft. Return the same missing-resource response for foreign and
  unowned/nonexistent identifiers after the caller's own authority is checked.

## 5. Accepted API contracts

Paths, response fields and status choices were **owner accepted on 2026-12-21**,
not automatically approved by source recovery. Retain the existing error envelope and server-generated request ID.
No issuer, subject, token or internal exception is projected into these responses.

| Operation | Permission | Accepted request / success contract |
| --- | --- | --- |
| `POST /api/v1/accounts` | `account:bootstrap` | Strict empty JSON object; 201 for newly committed account, 200 for existing active account; both return `{id}`; `Location: /api/v1/me` |
| `GET /api/v1/me` | `account:read` | No account identifier input; 200 `{id}` for the caller's active account; 403 `account_required` if not bootstrapped |
| `POST /api/v1/trips` | `trips:create` | Existing strict `{label}` input and three-field trip response; 201 and existing detail `Location`; create ownership atomically |
| `GET /api/v1/trips/{trip_id}` | `trips:read` | Existing UUID input/three-field response; 200 only for the caller's associated draft; foreign, unowned and missing drafts return the same 404 |
| `GET /api/v1/trips` | `trips:read` | Accepted bounded offset list described below; no owner/account filter supplied by the client |

Except on explicit bootstrap, an absent internal account must return
sanitized 403 `account_required` rather than silently bootstrap. Disabled accounts
return the existing sanitized 403 `permission_denied` for all account and trip
operations. Missing/unacceptable bearer credentials produce the existing
401 plus Bearer challenge; verified insufficient permission produces existing 403.
Authenticated invalid labels, extra fields, paths and query values use sanitized
422; database unavailability follows the existing sanitized 503 contract.

For malformed requests combining authentication and framework validation errors,
use the accepted framework-native policy in section 1.3; do not invent a
precedence middleware. Test malformed-JSON/missing-token and ordinary well-formed
401/403/422 cases separately; neither path may query protected data or echo
credentials. Primary security-negative fixtures must otherwise be valid.

**Accepted bounded list:** `limit` defaults to 20, range 1–50; `offset` defaults
to zero and is a nonnegative integer. Filter by the caller's active account before
ordering/pagination, using `created_at DESC, id DESC`; fetch at most `limit + 1`
rows after the offset. Return `{items: [existing trip response], next_offset:
integer|null}`. Set the next offset to the requested offset plus delivered count
only when an extra row proves another page exists; otherwise null, including an
empty list. Expose no cross-user totals. Invalid query/ownership fields receive
sanitized validation errors. Offset pagination is not a consistent snapshot under
concurrent inserts and is not a large-volume performance guarantee. Keyset/100-row
pagination remains an unapproved alternative; OPEN-09 and broader OPEN-15 stay open.

### 5.1 Critical public-route transition gate

The existing POST/detail routes remain unauthenticated **until** an explicit 3E
implementation authorization changes that contract. Do not silently alter them
during this design task or account-only work.

Before any owned draft can be written, protect all applicable existing routes in
the same reviewed change, including direct API access. Do not leave a public
Milestone 2 GET capable of retrieving an owned row, or a public write path capable
of forging associations. Do not retain an alternate anonymous customer API or
authentication-off environment toggle. Keep old unauthenticated tests as historical
evidence; update current regression expectations only under explicit approval of
the changed access contract. Preserve successful trip payload/validation semantics.

An older API process can still expose the unchanged draft table even after a
schema revision changes: failing readiness is not itself a data-route firewall.
Use a new explicitly owned target and establish that no old anonymous API instance
serves that target before creating owned rows. Do not stop unrelated processes or
repurpose their databases; stop implementation on an ambiguous target/old-server
identity instead. Include this mixed-version exposure risk in the review gate.

## 6. Forward-only migrations and local database safety

The next approved revision must extend `20261201_0001` in one linear chain;
allocate its new revision ID during implementation. Never rewrite that revision,
reuse an old evidence database, or use ORM `create_all` as migration acceptance.

**Owner-approved slice boundary:** use two successive forward revisions. `H_accounts`
and `H_ownership` below are symbolic review labels, not allocated revision IDs.

| Slice / supported head | Schema introduced | Runtime grants and readiness |
| --- | --- | --- |
| Backend account foundation / `H_accounts`, child of `20261201_0001` | `accounts` only; existing `trip_drafts` unchanged; no ownership table or associations | Required account SELECT and narrowly scoped bootstrap INSERT plus existing trip/revision access. Readiness requires exactly `H_accounts`, the existing draft schema and the approved account constraints/access; it must not require the not-yet-created ownership table. |
| Owned-draft enforcement / `H_ownership`, child of `H_accounts` | `trip_draft_ownership` and its approved foreign keys/index; preserve account/draft schemas and existing rows | Add only required association SELECT/INSERT. Readiness requires exactly `H_ownership` and the draft, account and ownership constraints/access. Protect the routes under section 5.1 before creating owned rows. |

The account-only slice exposes no owned-draft operations and does not claim
customer trip authorization. Its existing local synthetic routes stay unchanged
until the separately authorized ownership slice. Each slice packages its own
supported head and readiness expectations. After the ownership slice, an
account-only target fails readiness under the newer application; do not migrate
retained evidence databases merely to make them ready again.

Plan upgrades from an empty allocated target and from the exact existing revision
with synthetic legacy rows. Compare legacy rows before/after; prove no ownership
was assigned. New schema/grants/readiness are part of the same reviewed contract.
For the ownership slice, use fresh allocations for both an empty-to-`H_ownership`
upgrade and an `H_accounts`-to-`H_ownership` upgrade with seeded synthetic legacy
drafts/accounts. Do not advance the previous slice's retained test allocations.
Readiness must verify the exact slice-specific revision, schema and runtime
access above, failing closed on old/missing schema. Never migrate during
application startup or a readiness request.

Use the migration/DDL owner, never the API role, for schema operations. Grant
only required SELECT and narrowly scoped INSERT grants for the new tables;
no API UPDATE/DELETE, role creation or DDL authority. Do not grant the runtime
an account-reactivation capability. Catalogue visibility alone is not proof of
the necessary runtime grants; verify actual permitted and prohibited operations.

All live migration/persistence checks need **new** allocations with recorded
intent, database OID, owner, allocation marker and cluster identity. Preserve the
development database, previous 2D–2F allocations, PostgreSQL volume and original
rows. Never infer destructive authority from a name prefix. No automatic database
deletion, downgrade or reset is proposed. A 3E data-loss reversal requires a
separately approved forward correction or verified backup recovery; this draft
does not authorize dropping account/ownership tables to make tests pass.

## 7. Accepted sequence — each execution slice separately authorized

The backend-first sequence below was accepted on 2026-12-21; it does not invent
a 3D.2d definition. Implementation has not begun. Each execution slice needs its
own explicit authorization and independent review gate; browser custody is deferred.

| Slice | Boundary | Exit evidence |
| --- | --- | --- |
| Contract gate — design accepted | Recovered/reconciled 3B details; owner accepted schema/API/error/legacy rules and two-revision sequence, with credential custody explicitly deferred | Dated approval in section 1.4; no executable product changes |
| Backend account foundation | `H_accounts` introduces accounts only, matching grants/readiness and explicit bootstrap/read; reuse injected API verifier; no ownership table, browser forwarding or owned-trip creation | Offline account/HTTP tests and authorized real PostgreSQL uniqueness, race, commit, slice-readiness and preservation evidence |
| Owned-draft enforcement | `H_ownership` introduces the association table and matching grants/readiness; protect current synthetic routes, add approved list and atomic association; no browser or provider activation | Fresh-allocation upgrade evidence, cross-account/legacy denial, direct-API tests, rollback/independent commit proof and full backend regressions |
| Browser/API integration gate | Only after explicit token-custody/identity-binding approval; typed API contracts and account/trip UI | Offline forwarding/session/CSRF tests; not a substitute for 3F provider/browser acceptance |
| Existing 3F, then 3G | Authorized isolated Keycloak/browser acceptance, then combined review | Real claim/cookie/runtime evidence and final scoped acceptance |

Likely implementation boundaries, **not files created by this task**:

- Existing [security package](../../packages/security/), [API dependencies](../../services/api/app/api/dependencies.py)
  and [API routes](../../services/api/app/api/v1/) for verified account/permission enforcement.
- Existing [domain](../../packages/domain/), [models](../../database/models/),
  [repositories](../../database/repositories/) and [migrations](../../database/migrations/)
  for account/ownership records and explicit transactions.
- Existing [shared schemas](../../packages/shared/schemas/), [readiness](../../database/readiness.py),
  [unit tests](../../tests/unit/), [contract tests](../../tests/contract/) and
  [integration tests](../../tests/integration/).
- Future frontend integration stays in the existing app and
  [API boundary](../../apps/web/src/lib/api/); no new deployable service or ORM in Next.js.

Reuse accepted package mappings and locks. Backend-first work has no demonstrated
need for an authentication-library upgrade. Any new package, runtime key provider,
schema/permission expansion or unexpected dependency churn is a stop/review gate.

## 8. Verification and negative-test matrix

These are required **future** tests for the accepted design, not results of this task. Every critical
negative begins with a proven valid control, changes the intended condition only,
asserts the exact error and database/session lifecycle, and checks unrelated
valid operations. Follow the L2/A2 test-isolation lessons; count alone is not proof.

| Requirement / threat | Verification | Environment |
| --- | --- | --- |
| Anonymous access / wrong exact scope | Otherwise-valid protected requests return 401/403 without use-case data access; `openid` and similar names grant nothing | Offline |
| Identity spoofing / email linking | Request-supplied subject/issuer/account/owner rejected; resolve only verified issuer/subject; exact case/issuer distinctions retained | Offline + PostgreSQL |
| Duplicate bootstrap / disabled account | Parallel same-identity bootstrap leaves one row and stable ID; disabled row is not reactivated; passive reads create no row | New PostgreSQL allocation |
| Cross-user read/list | Two independently bootstrapped identities; A cannot read B, list B or choose B as owner; verify direct API calls, not just UI | Offline contracts + PostgreSQL |
| Legacy exposure / public bypass | Seeded legacy rows remain byte/field-identical and unbound; no customer route retrieves them; no anonymous route exposes owned rows | PostgreSQL + HTTP |
| Partial ownership write | Inject failure after draft flush/before association or commit; independent connection sees no orphan; next valid request succeeds | PostgreSQL |
| Transaction ownership | Dependency spies prove no SQL before the use-case transaction begins; account lookup and permitted writes use that same transaction; failures roll back and close without an extra begin/commit owner, and the next request succeeds | Offline + PostgreSQL |
| Commit ordering | Offline transaction spy plus independent committed read after HTTP response; a savepoint-only fixture is insufficient | Offline + PostgreSQL |
| Migration/grant mismatch | Verify `H_accounts` independently without an ownership table; fresh empty/`H_accounts` targets upgrade to exact `H_ownership` schema/grants; original revision and earlier allocations stay unchanged; incorrect-head readiness fails closed and API cannot administer schema | PostgreSQL |
| Expired or mismatched provider token | Existing verifier tests remain; later handoff must reject ID-token substitution and otherwise-valid access token for a different session identity | Offline; real profile in 3F |
| Cookie/token exposure or unsafe forwarding | Later handoff tests cover size, expiry, no refresh, restart, CSRF, allowlisted destinations, logout cleanup and redaction without real secret fixtures | Offline; browser transport in 3F |
| Query/pagination abuse | Enforce limit 1–50 and nonnegative offset; reject malformed/extra ownership inputs; SQL-like labels stored literally; invariant ownership filtering before pagination | Offline + PostgreSQL |
| Packaging and import safety | Editable/wheel imports, migration assets, deterministic offline collection, no provider/DB/network setup on import | Offline |

Proposed disposable-copy mutations: remove issuer/subject association equality,
omit an ownership query predicate, substitute the request's owner ID, bypass
disabled-account denial, or move commit after HTTP success. Each must cause a
targeted meaningful failure, not an unrelated invalid-fixture/setup error.
Do not mutate accepted source or rewrite old evidence to perform these checks.

### 8.1 Original 3B E1–E7 traceability

These labels originated as historical proposed acceptance criteria, not previously
executed 3E tests or proof of wholesale historical approval. The current owner
acceptance preserves their intent under the two-revision contract in sections 6–8.

| Original criterion (3B section 10, checkpoint 3E) | Accepted planned coverage — not execution evidence |
| --- | --- |
| E1: one forward head; packaged assets outside checkout | Sections 6–8: linear slice-specific heads, migration resources and installed-package checks; two sequential revisions still mean one head |
| E2: unique account/concurrent bootstrap | Section 4.1 and duplicate-bootstrap test row; no reassignment/reactivation |
| E3: atomic draft/ownership | Sections 4.2 and 8: one use-case transaction, injected rollback and independent-connection proof |
| E4: direct API create/list/get ownership | Sections 5 and 8: exact scopes, owner-filtered queries, equivalent foreign/unowned/missing 404 |
| E5: unchanged legacy persisted fields | Sections 4.3, 5.1 and 6: no backfill; before/after row comparison and inaccessible customer data |
| E6: exact schema/readiness/grants | Section 6 and migration/grant test row: each slice independently verified; incorrect heads denied |
| E7: new target identities; old resources unchanged | Sections 6 and 10: purpose/OID/owner/cluster/marker guards, retained allocations and preservation |

## 9. Owner decisions and unresolved register

No OPEN identifier is closed or rewritten by this draft.

| Review item | Decision / remaining gate | Blocks |
| --- | --- | --- |
| E-DEC-01: source recovery | Resolved information gap: verified historical reports/provenance are available; their historical proposal status is retained | No remaining recovery blocker |
| E-DEC-02: implementation ordering | Accepted 2026-12-21: backend-first account foundation, then ownership, with two successive revisions; browser forwarding separately gated | No design blocker; each execution scope still needs authorization |
| E-DEC-03: exact fields/routes/errors/list shape | Accepted 2026-12-21: section 1.3 and sections 4–6, including mixed-invalid request outcomes and the public-route transition | No remaining backend contract-choice blocker; implementation/verification pending |
| E-DEC-04: browser credential custody and trusted identity binding | Explicitly deferred 2026-12-21; server-private custody remains an unselected candidate | Browser/API integration, not isolated backend tests |
| E-DEC-05: future verification targets and retained evidence | Approve exact new database allocations and stable retained/independent backup locations before live checks | Live persistence verification |

- **OPEN-02:** local Keycloak direction stays accepted; production provider and
  broader role model remain open. No new provider comparison is required merely
  to implement the accepted backend boundary. Real local realm/client/audience,
  exact business-scope grants and token-shape evidence remain integration gates.
  API runtime JWKS/rotation is absent; do not pretend BFF JWKS fetching configures
  FastAPI keys. Approve a bounded key-source strategy before real API integration.
- **OPEN-14:** preserve accepted Python/customer npm conventions. Workers and other
  packaging concerns remain open; no new tooling is selected.
- **OPEN-15:** this draft narrows only synthetic self-owned create/list/view and
  account access, not the full customer MVP or production performance metrics.
- **OPEN-16:** no family/delegation/payer or production revocation decision. Local
  expiry and copied-cookie/token limitations remain separately documented.
- The other thirteen OPEN items retain their existing dispositions.

## 10. Preservation, exclusions and review completion

Follow the [preservation policy](../../docs/development/EVIDENCE_PRESERVATION.md).
Choose authoritative retained/backup destinations before consequential future
verification; never reuse or overwrite collection `2026-12-20-001` or historical
tmp evidence. Keep authentic surviving records, new verification and missing
historical records distinct. The 7,339-file historical loss includes 78 substantive
records; owner-qualified acceptance does not recover execution provenance or
establish its timing/cause. The merged record distinguishes independently verified
local restoration from owner-reported remote storage/protection.

The initial design task created this draft and its documentation branch. The
2026-12-21 owner-authorized six-path continuity update imports historical sources,
adds the permanent reference, links AGENTS.md and reconciles this draft. The
subsequent approval-record update changes only this specification and continuity
reference. None of these tasks runs product tests/services or creates
account/migration/provider configuration.
Application source, locks, accepted contracts, OPEN rows and historical evidence
remain protected. Static checks are not application or interoperability evidence.

Current README, overview, limitations and some development-contract status text
predate the merged authentication work. A separately scoped status reconciliation
may point to the latest records, preserving historical evidence; it is not done
silently as part of this approval-record update.

Design approval is recorded: E-DEC-02/03 accepted, browser handoff explicitly
deferred. The remaining next gate is a concrete, separately authorized backend
account-foundation implementation/test scope, with E-DEC-05 resolved before any
live checks. Other unresolved choices are not frozen by this decision.
Do not provision Keycloak, migrate
development, add token custody, create a public customer release, or begin 3F/3G
without their own authority. No Git staging, commit, push or PR is authorized here.
