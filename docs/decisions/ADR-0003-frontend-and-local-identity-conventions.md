# ADR-0003: frontend and local identity conventions

- Recorded: 2026-12-05.
- Status: **Accepted for the bounded local Milestone 3 design**, from the owner's
  explicit approval of the 3B report and final addendum. Only checkpoint 3C is
  authorized for implementation. No production readiness follows.
- Authority: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
  [ADR-0001](ADR-0001-monorepo-architecture.md),
  [ADR-0002](ADR-0002-python-api-database-conventions.md), and the owner's 3C task.
- Evidence: [3C baseline](../engineering-log/MILESTONE_3C_BASELINE.md).

## Context and human decision

Milestone 2 merged through PR #2 at
`395b1d972813ea949c5dd4fd4f6a1d61577b4919`. The owner accepted 3A for progression,
approved the bounded 3B report/addendum (including the Clerk comparison), and
then authorized 3C static frontend foundation only. The design originally existed
in the owner/assistant conversation; this record captures its approved local
direction without manufacturing an earlier repository specification or approval.

## Accepted local direction

- One private root npm workspace containing only `apps/web`, one root lockfile,
  Next.js App Router, React and strict TypeScript. No pnpm/Nx/Turborepo, admin
  application, new shared package or backend layer. Select exact compatible
  versions during 3C; keep the uv/setuptools Python dependency graph unchanged.
- Add only the explicit `travel_concierge_security` package mapping and inert
  initializer in the existing security boundary. Identity behavior starts no
  earlier than a separately authorized 3D. Preserve the four existing roots.
- FastAPI remains the business API. Browser presentation must not own SQL,
  business authorization or trust browser-supplied ownership. Typed contracts
  come from reviewed API schemas, not invented endpoints.
- Local identity direction: Keycloak, not a production-provider selection.
  Clerk, Auth0 and Cognito remain production candidates. No provider is configured
  by 3C. The comparison favored local reproducibility and explicit OIDC/token
  controls over managed-service convenience; no benchmark was performed.
- Local encrypted, short-lived HttpOnly browser sessions have accepted copied-
  cookie/token replay limitations. Retain the design's five-minute access/session
  maximum, no automatic refresh, bounded clock allowance (30 seconds), separate
  OIDC transaction secrets and 3,800-byte cookie-value budget. Browser logout is
  not immediate revocation of a copied token. This is local testing policy only.
- Later authentication uses authorization code/PKCE, nonce/state, exact redirects,
  CSRF/origin checks and independent API JWT verification. Proposed local scopes
  accepted in this bounded design are `openid`, `account:bootstrap`, `account:read`,
  `trips:create`, `trips:read`; no email/profile/offline-access scope is needed.
- Later account binding uses a unique trusted issuer/subject pair and internal
  UUID; no email linking or identity from request bodies. Only explicit verified
  bootstrap creates an account. Disabled accounts are not reactivated.
- Later create/list/view operations remain synthetic. Preserve the three-field
  draft table and add separate account/ownership tables through a new revision;
  legacy drafts stay unchanged, unbound and inaccessible. New draft and owner
  bind atomically; SQL filters ownership. No edit/delete/claim/transfer endpoint.
- Later schema evolution is forward-only, with exact readiness/grants and new
  purpose-bound, OID/owner/cluster-verified targets. Preserve all previous
  allocations and historical migration round-trip evidence. Never infer
  destructive authority from a name prefix.

The previous paragraphs are design decisions, not implementation or provisioning
permission. Exact account/schema fields and API contracts remain those in the
approved 3B report; 3C does not introduce them or rewrite Milestone 2's contracts.

## Alternatives and consequences

Separate frontend locks duplicate tooling; npm workspaces are the smallest agreed
shared workflow. pnpm is viable but adds a tool policy. Authentication SDKs can
own sessions, but stacking Clerk-native sessions and an independent BFF session
would duplicate lifecycle controls. Generic OIDC remains the local direction.
An ownership column is simpler to query but changes the existing draft schema;
the accepted association preserves legacy rows with an extra join and explicit
atomic-write requirement. Short encrypted sessions avoid a session store but
cannot provide immediate copied-cookie revocation. These are trade-offs, not
measured performance claims.

## Scope gates and OPEN decisions

3C: static shell, packaging and offline validation. 3D: authentication/session
boundaries. 3E: accounts/ownership/migrations. 3F: isolated real OIDC/browser
acceptance. 3G: combined verification/review readiness. Every later checkpoint
needs a new authorization; no implicit progression or Git publication.

All 17 OPEN identifiers remain. OPEN-02 has only a local provider/identity
direction; production remains open. OPEN-14 has Python and bounded customer
frontend conventions; workers remain open. OPEN-15 is narrowed only to local
synthetic create/list/view, not the complete customer MVP. OPEN-16 has a local
session policy, not family invitations, delegated expiry or payer authority.
No supplier, production, cloud, CI/release or financial choice is settled here.
