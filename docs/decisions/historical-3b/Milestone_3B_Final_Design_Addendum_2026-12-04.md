# Milestone 3B — Final Design Addendum

**Recommendation:** retain **Keycloak for local Milestone 3 testing**. Clerk is a credible managed alternative, particularly for frontend integration, but its native session model would require revising the proposed BFF design rather than adding another session layer.

The identity provider, account/schema contracts and packaging choices remain **proposed**.

## 1. Approval boundary

The owner has approved **short-lived encrypted application sessions for local testing only**, with documented copied-cookie and token replay limitations.

This approval:

- Does not select an identity provider.
- Does not approve account, ownership, migration or packaging changes.
- Does not authorize implementation or identity-provider setup.
- Does not establish a production session policy or immediate revocation guarantee.

The earlier five-minute lifetime, no-refresh behavior and clock-skew allowance remain the recommended concrete configuration for design freeze; they should be recorded explicitly alongside the other pending technical choices.

## 2. Updated provider comparison

Official documentation was reviewed on **December 4, 2026**. The following are engineering assessments, not results from installed integrations.

| Area | Clerk | Keycloak | Auth0 | Amazon Cognito |
|---|---|---|---|---|
| **Next.js integration** | Dedicated SDK, authentication components and server helpers | Generic OIDC integration; more application glue | Dedicated Next.js SDK | Amplify integration or generic OIDC |
| **FastAPI verification** | Official Python SDK or JWT verification; requires Clerk-specific token profile | JWT/JWKS verification with configured audience and client | JWT/JWKS verification for the registered API audience/scopes | JWT/JWKS verification with Cognito-specific claims |
| **Session lifecycle** | Native model owns browser sessions, token refresh and handshake | Provider owns SSO; application owns its BFF session | Provider SSO plus SDK-managed application session, or generic BFF | User-pool login/token lifecycle plus application session |
| **Local reproducibility** | Development instance and testing helpers; real authentication remains externally dependent | Local, version-pinned instance and reproducible realm configuration | Tenant and network required | AWS user pool and network required |
| **Operational complexity** | Low identity-server burden; external configuration and availability dependencies | Highest server/configuration responsibility; Docker resources required | Low identity-server burden; tenant/configuration lifecycle remains | AWS configuration, regions, user pools and operational permissions |
| **Security implications** | Native browser-readable session token differs from the proposed HttpOnly BFF boundary | Can retain browser tokens solely inside the encrypted BFF cookie | Encrypted-cookie application sessions are supported; configure one session implementation | Depends on integration approach; generic server-side OIDC can retain the BFF boundary |
| **Portability** | Native SDK/session/organization coupling; OAuth mode is more portable | OIDC is portable; mappings and roles still require adaptation | OIDC is portable; SDK, Actions and organization features introduce coupling | OIDC is portable; AWS configuration and claim conventions introduce coupling |

Primary references: [Clerk Next.js](https://clerk.com/docs/nextjs/getting-started/quickstart), [Clerk Python SDK](https://github.com/clerk/clerk-sdk-python), [Keycloak OIDC](https://www.keycloak.org/securing-apps/oidc-layers), [Keycloak Docker](https://www.keycloak.org/getting-started/getting-started-docker), [Auth0 Next.js](https://auth0.com/docs/quickstart/webapp/nextjs), [Auth0 encrypted-cookie model](https://support.auth0.com/center/s/article/Security-Model-Comparison-auth0-react-v-nextjs-auth0), [Amplify Next.js](https://docs.amplify.aws/nextjs/frontend/server-side-rendering/) and [Cognito JWT verification](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html).

### Costs and external dependencies

- **Clerk:** pricing currently distinguishes monthly retained users and retained organizations; organization and security features can introduce plan dependencies. Development feature availability must not be mistaken for production entitlement. [Clerk pricing](https://clerk.com/pricing)
- **Keycloak:** local compute, storage, maintenance and upgrade effort; no hosted identity tenant is needed for local verification.
- **Auth0:** MAU- and feature-dependent plans; tenant availability and commercial limits remain external dependencies. [Auth0 pricing](https://auth0.com/pricing)
- **Cognito:** MAU/tier-dependent costs, with separate messaging charges where used. Requires authorized AWS resources. [Cognito pricing](https://aws.amazon.com/cognito/pricing/)

No projected bill is justified without usage and feature assumptions.

### Future family and delegated authorization

Clerk Organizations supplies memberships, invitations, roles and permissions. Auth0 Organizations offers organization-aware membership and access features. Keycloak offers roles/groups; Cognito offers user-pool groups. [Clerk permissions](https://clerk.com/docs/guides/organizations/control-access/roles-and-permissions), [Auth0 Organizations](https://auth0.com/docs/manage-users/organizations), [Keycloak administration](https://www.keycloak.org/docs/latest/server_admin/index.html), [Cognito groups](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools-user-groups.html)

**None automatically represents permission to act for a traveller, approve a particular offer, or authorize a payer.** Those remain application-enforced, resource-specific decisions under OPEN-16 and the later delegation milestone. Organization membership must not silently become family or financial authority.

## 3. Clerk and the approved local session policy

### Clerk-native integration

Clerk documents a short-lived session JWT, normally refreshed by its frontend SDK. Its application-domain session cookie is intentionally accessible to JavaScript; a separate client mechanism maintains the longer session. [How Clerk works](https://clerk.com/docs/guides/how-clerk-works/overview)

Adding the proposed independent encrypted BFF session would create overlapping controls:

- Two expiry and renewal mechanisms.
- Two logout paths.
- Potential disagreement between Clerk’s authenticated state and the application cookie.
- Additional synchronization and failure cases.

Wrapping a Clerk token also cannot extend that token’s validity. Renewing it through Clerk would introduce lifecycle behavior beyond the proposed no-refresh BFF design.

**Recommendation:** do not combine Clerk-native application sessions with an independently authoritative BFF session without a specific, reviewed requirement. If Clerk-native becomes preferred, request approval to replace the application-session design and document its different browser/token boundary.

### Clerk as an OAuth/OIDC provider

Clerk also supports OAuth applications, custom scopes and PKCE. That permits a conceptually cleaner arrangement: Clerk acts as the provider, while Next.js owns the single application session. An upstream provider SSO session is normal and is not a duplicate application session.

However, its current documentation states:

- OAuth access tokens expire after **one day**.
- Authorization-code grants issue refresh tokens and include `offline_access` even when not requested.

Those are materially different from the proposed five-minute access-token profile. [Clerk OAuth implementation](https://clerk.com/docs/guides/configure/auth-strategies/oauth/how-clerk-implements-oauth)

A five-minute cookie does **not** by itself constrain replay of a longer-lived bearer token directly against FastAPI. Selecting this mode would require proving a supported shorter lifetime or approving a different, explicitly bounded API token-age policy. Refresh tokens could be discarded, but their issuance must still be acknowledged.

I did not establish a documented configuration that makes this mode a drop-in match for the proposed token lifetime. This is a compatibility gap, not a claim that Clerk cannot support a suitable design.

### Provider recommendation

**Recommend Keycloak locally** because it offers:

- Reproducible local provider state.
- Configurable access-token lifespan.
- Explicit API audience and scope configuration.
- A straightforward fit with the approved encrypted-session approach.

Its greater configuration and maintenance burden is accepted only as a proposed local-testing trade-off. Production provider selection remains unresolved among all four candidates.

## 4. Contract clarifications for design freeze

All changes below remain **recommended, not approved implementation**.

### A. Scopes and account bootstrap

For the proposed local Keycloak profile, request:

`openid account:bootstrap account:read trips:create trips:read`

Do not request `profile`, `email` or `offline_access`. Discard any returned refresh token without storing or logging it.

Configure custom scopes so their granted names appear in the access token. Restrict eligibility to the approved local test users/client; disable self-registration and unnecessary grant types. Merely requesting a scope never establishes permission. Keycloak supports explicit scope emission and role-based scope eligibility. [Keycloak client scopes](https://www.keycloak.org/docs/latest/server_admin/index.html)

| Operation | Required scope | Account policy |
|---|---|---|
| `POST /api/v1/accounts`, exact body `{}` | `account:bootstrap` | Resolve/create only the verified issuer/subject pair |
| `GET /api/v1/me` | `account:read` | Existing active account |
| `POST /api/v1/trips` | `trips:create` | Existing active account becomes owner |
| Draft GET/list | `trips:read` | Existing active account; ownership-filtered query |

Bootstrap is explicit, not an automatic side effect of every authenticated request. Concurrent bootstrap must return one binding. It must never reactivate a disabled account.

No email-based linking, browser-selected account ID, account transfer or provider-switch migration is implied. Switching issuers requires a separately reviewed identity-mapping policy.

### B. Access-token validation and authorization

FastAPI must independently validate:

- Trusted issuer and configured JWKS source.
- Fixed permitted algorithm and signature.
- API audience and provider-specific client/token-purpose claims.
- Subject, expiry, issued-at, permitted lifetime and relevant time bounds.
- Granted operation scopes.

Do not treat Clerk, Keycloak and Cognito claim profiles as interchangeable. For example, Clerk session-token `azp` represents an originating frontend URL, while Cognito access-token validation includes `token_use` and `client_id`. [Clerk token claims](https://clerk.com/docs/guides/sessions/session-tokens), [Cognito verification](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-verifying-a-jwt.html)

Reject identity headers and owner IDs as authority. Never enable an anonymous fallback when provider configuration fails.

Retain these outcomes:

- **401:** missing, invalid, expired or wrong-purpose credentials.
- **403:** authenticated identity lacking permission, provisioned account or active status.
- **404:** missing, foreign-owned and legacy-unowned drafts, with the same public error semantics.
- **422:** invalid authenticated input.
- **503:** unavailable required authentication keys or database resources.

Preserve request IDs, sanitized envelopes and appropriate authentication challenge headers. Provider SDK redirects/default errors must not replace the API contract.

### C. Browser session and CSRF

Retain one authoritative Next.js application-session implementation.

Recommended concrete settings:

- Maximum five-minute application/access-token lifetime; no sliding extension or automatic refresh.
- HttpOnly, Secure, host-scoped session cookie.
- Separate short-lived OIDC transaction state, with state, nonce and PKCE.
- Exact registered callbacks and allowlisted return destinations.
- Exact-origin checks plus transaction/session-bound CSRF proof on login, logout and business writes.
- No-store authenticated responses; no tokens in session JSON, browser storage or logs.
- Enforced cookie-size limit; fail closed rather than truncating or adding improvised chunking.

The API accepts bearer credentials, not the BFF session cookie.

Logout clears the application cookie, but copied cookies/tokens may remain usable within their enforced lifetime. Provider logout and application logout are distinct. Session expiry also does not guarantee password re-entry: a subsequent explicit sign-in may reuse provider SSO.

### D. Atomic ownership and legacy preservation

Retain the proposed separate ownership table, pending approval.

The transaction sequence must be explicit:

1. Verify token and scopes without a database query.
2. Begin the route’s SQLAlchemy transaction.
3. Resolve the active internal account.
4. Insert the draft and its ownership binding.
5. Commit before returning success.

Account lookup must not accidentally autobegin the shared session before another `session.begin()`.

Injected failure after draft flush or ownership insertion must roll back both records. An independent connection must prove this, and the next request must succeed.

Owned reads/listing apply account filtering in SQL. No public claim/transfer endpoint is introduced.

Historical synthetic drafts remain unchanged and unowned. They must not be assigned to the first signing-in user or exposed through customer routes.

### E. Migrations and allocation

- Append a new revision; preserve the accepted initial migration.
- Keep one migration head and exact schema/readiness checks.
- Use migration credentials for DDL and narrowly scoped API grants.
- Refuse Milestone 3 destructive downgrade; use forward correction.
- Preserve historical Milestone 2 round-trip testing on separate fresh targets.
- Allocate new purpose-bound local UI/test databases with verified OID, ownership, marker and cluster identity.
- Do not reuse retained evidence databases or infer authority from a name prefix.
- Never migrate at startup/readiness or automatically delete allocations.

These remain pending database-policy approvals.

### F. Packaging and compatibility

Keep the proposed private npm workspace and existing Python packaging boundaries. Resolve exact versions rather than combining independently selected “latest” releases.

Compatibility gates must cover:

- Supported Node LTS, Next.js/React peer requirements and selected authentication libraries.
- Python 3.11 compatibility and the new security-package mapping.
- Locked clean installs and dependency health.
- Editable/wheel imports outside the checkout.
- Migration assets remaining packaged.
- Imports and offline collection requiring no provider/database access.
- No secrets in generated frontend output.

Node 26 remains the proposed LTS baseline; exact dependency compatibility is unverified. [Node release status](https://nodejs.org/en/about/previous-releases)

## 5. Exact recommended scope for 3C

**Checkpoint 3C: Packaging and Static Frontend Foundation only.**

If separately authorized, include:

1. Private root JavaScript workspace and one lockfile, containing only the `customer frontend`.
2. Exact tool/dependency versions and compatibility evidence.
3. A buildable static Next.js shell with type checking, linting and focused offline checks.
4. Explicit packaging of the existing `security boundary`, without authentication behavior.
5. Necessary updates to `Python packaging`, `the Python lockfile` and installed-package verification.
6. A checkpoint baseline and narrowly approved current-status documentation reconciliation.

**Acceptance gate:** reproducible installation/build, clean dependency resolution, outside-checkout package verification, preserved offline API behavior and no secret-bearing output.

**Excluded from 3C:** sign-in/session implementation, token-verification middleware, account routes/models, ownership changes, migrations, identity-provider setup, Docker changes and database allocation.

Stop on dependency incompatibility, unexpected source/resource state, secret exposure or a need to broaden scope. Passing 3C does not authorize 3D.

## 6. Final approval matrix

| Classification | Decisions |
|---|---|
| **Previously approved** | Foundation architecture/boundaries; accepted Milestone 2 implementation; progression through 3A |
| **Newly approved — local only** | Short-lived encrypted application sessions with copied-cookie/token replay limitations |
| **Recommended, unapproved** | Local Keycloak; concrete lifetime/CSRF settings; scopes/bootstrap; API authorization contracts; account/ownership schema; allocation/migration policy; packaging/libraries; bounded 3C scope |
| **Deferred production decisions** | Production provider, session/revocation policy, security operations, availability/sizing, commercial commitments and deployment |
| **Still open beyond this slice** | Broader customer MVP, family/delegated/payer authority, worker packaging and other unresolved OPEN concerns |

All **17 OPEN identifiers remain preserved**. This addendum closes none of them.

## 7. Repository preservation and remaining approvals

Verified:

- Branch: `main`
- HEAD: `395b1d972813ea949c5dd4fd4f6a1d61577b4919`
- Working tree clean; nothing staged; no conflicts.
- All **182 Git-visible file hashes**, index bytes and index entries unchanged.
- Foundation validator: exit **0**; 143 directories, 9 required documents, 571 Markdown links and 25 ignore protections.
- `git --no-optional-locks diff --check`: exit **0**.
- `git status --short --untracked-files=all`: empty.

**Created: 0. Modified: 0. Deleted: 0.** No dependencies, application tests, database operations, identity setup or Docker commands were run. Historical evidence and the Foundation Specification remain unchanged.

The remaining owner decisions are:

1. Select Keycloak for local testing, or request a revised Clerk-based session design.
2. Freeze the concrete local session/token parameters.
3. Approve scopes, bootstrap and API authorization contracts.
4. Approve accounts, ownership association and legacy-data policy.
5. Approve forward-only migration and purpose-bound allocation safeguards.
6. Approve packaging/library choices and separately authorize the bounded 3C scope.

No implementation is authorized by this addendum.
