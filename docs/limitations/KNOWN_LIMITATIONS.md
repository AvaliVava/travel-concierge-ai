# Known limitations and open decisions

Source: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
especially sections 1.5, 7, 9-11, and 14-16. Updated: 2026-12-05.

## Current capability limits

Checkpoint 2B implements mapped backend packaging, locked dependencies, the local
FastAPI foundation, explicit schemas and offline tests. Following independent
acceptance of 2B, authorized 2C added local PostgreSQL 18.7, separate roles and
verified SQL connectivity; see the [2C log](../engineering-log/MILESTONE_2C_BASELINE.md).
Checkpoints 2A-2D are accepted for progression. Authorized 2D adds only synthetic
trip-draft persistence, one revision and real connectivity/schema readiness;
see the preserved [2D log](../engineering-log/MILESTONE_2D_BASELINE.md).
Milestone 2 subsequently merged through PR #2; its original reports retain their
historical restrictions. [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md)
records approved local 3B direction. [3C](../engineering-log/MILESTONE_3C_BASELINE.md)
implements only a static Next.js shell, offline tooling and an inert installable
security package. No account, session, API forwarding or trip operation exists
in the frontend. The detail route renders a shell for any segment; it does not
validate an identifier, retrieve a draft or enforce ownership. The loading
component is presentation only. Development remains deliberately unmigrated.
Agents, identity/delegation, tools/suppliers, booking,
payment/refunds, monitoring and notifications remain planned.
No capability is `production_ready`.

Dependencies were installed only into isolated checkpoint environments. Editable
and wheel verification and offline results are scoped in the
[2B engineering log](../engineering-log/MILESTONE_2B_BASELINE.md). Local Docker/SQL
checks are recorded separately for 2C. The [2E log](../engineering-log/MILESTONE_2E_BASELINE.md)
records independent-connection/recreated-app commit proof, injected rollback,
constraints, faults and two fresh reversed-order suites, later accepted through
the unchanged [2F report](../engineering-log/MILESTONE_2F_VERIFICATION_DRAFT.md). One
undefined-table 500/503 mismatch was diagnosed before a narrow handler correction.
No supplier, evaluation, CI/deployment or
production test is claimed.
The Starlette test client emits an HTTPX deprecation warning; no HTTPX2
library was added. Credential-pattern scanning remains limited detection.

The local allocator's CREATEDB privilege is cluster-wide and cannot enforce a
database-name prefix. It cannot connect to development and has no superuser,
role-administration or membership authority, but can create/administer its own
databases. The bootstrap account is a separate local superuser. Windows host
administrators and Docker access remain trusted. Private file-backed credentials
and loopback binding are local controls, not production security approval.
2D's explicit allocator records intent/OID/owner/allocation marker and hands a
new empty database to the DDL owner using a bounded bootstrap operation. No role
memberships are added. Online migrations require that exact recorded identity;
there is no database deletion/automatic cleanup command. Both diagnostic and
successful 2D databases and all nine fresh 2E diagnostic/verification allocations
are retained for review. Test-only cleanup targets exact synthetic row IDs in
verified new allocations; no database deletion is automated. The registry/marker is
a local operational guard, not protection from a malicious host administrator.
Manual rotation remains unverified. Runtime grants are only schema USAGE,
trip-draft SELECT/INSERT and Alembic-version SELECT. Downgrade loses draft rows;
schema reversal cannot recover their data. Development migrations are not exposed
by the current guarded runner; any future broadening needs separate review.

Supplier eligibility/contracts, current inventory, booking authority, independent
ticket/hotel confirmations, durable financial state, compensation/refunds,
idempotency, reconciliation, operational recovery, and legal/privacy requirements
must be established before relevant releases. No live customer data or funds are
authorized. General web results must never be presented as live bookable inventory.

## Complete unresolved register (source section 14)

| ID | Decision / dependency | Preserved disposition |
| --- | --- | --- |
| OPEN-01 | Exact model provider(s), model routing and cost budget | Not selected |
| OPEN-02 | Identity provider (Cognito/Auth0/Keycloak), precise role/permission model | Local Milestone 3 Keycloak direction accepted in ADR-0003; no setup yet; production provider/roles remain open, with Clerk also considered |
| OPEN-03 | Flight inventory and ticketing partner, eligibility, settlements | Supplier candidates only |
| OPEN-04 | Hotel inventory/booking partner, coverage and commercial permission | Supplier candidates only |
| OPEN-05 | Payment provider(s), M-Pesa support, settlement and refund model | Not selected |
| OPEN-06 | Initial supported markets, currencies, jurisdictions and traveller types | Not finalized |
| OPEN-07 | Legal, privacy and travel-agency responsibilities for real sales | Requires professional/official verification |
| OPEN-08 | Detailed booking/payment state machines and cross-supplier compensation | Design before transaction stage |
| OPEN-09 | Target service levels, load and performance budgets | To benchmark |
| OPEN-10 | AWS region, runtime sizing, staging/production cost ceilings | To choose before provisioning |
| OPEN-11 | Specific observability backend and privacy settings | Candidate stack only |
| OPEN-12 | Initial scope of RAG, embeddings and any vector storage | Add only if justified |
| OPEN-13 | Public repository timing, license and disclosure review | Private initially; revisit |
| OPEN-14 | Precise project package/import layout and build system conventions | Partially decided: ADR-0002 Python API/database plus ADR-0003 local customer npm workspace/security mapping; worker/other packaging remains open |
| OPEN-15 | Scope of first customer-facing MVP and exact acceptance metrics | Local synthetic create/list/view direction accepted; only static presentation in 3C; complete customer MVP/metrics remain open |
| OPEN-16 | Exact handling of permission expiry, family invitations and payer authorization | Local short encrypted session policy accepted, not implemented; production expiry, family invitations and payer authority remain open |
| OPEN-17 | CI/CD gating and manual production approval policy | Define before release automation |

The Foundation Specification's register is preserved as historical baseline
text. The owner's subsequent 2026-11-10 [ADR-0002 approval](../decisions/ADR-0002-python-api-database-conventions.md)
decides only the Python API/database portion of OPEN-14; its identifier stays
open, and the other 16 rows retain their wording/dispositions. Unresolved portions
must not be treated as finalized implementation choices.

## Source discrepancies and incomplete decisions

1. **Foundation approval recorded.** The original draft-versus-task authority
   discrepancy is resolved by the owner's
   [2026-11-10 approval](../decisions/2026-11-10-foundation-approval.md) of the initial
   product and engineering baseline. Subsequent Milestone 2 approval partially
   decides OPEN-14. Historically, after independent acceptance of 2D, the 2E task
   authorized only tests and minimum corrections consistent with approved contracts.
   The current authorized implementation scope is limited to Milestone 3C's
   static frontend foundation; checkpoints 3D-3G remain unauthorized.
   Supplier integrations, production security, infrastructure sizing, and
   transaction-specific approvals remain pending. Production
   operations and readiness are not authorized or established by baseline approval.
2. **Canonical location.** The source arrived untracked at the repository root.
   Section 8.1 prescribes the product-requirements directory (or a separately
   decided specs location). It was moved unchanged to the linked location above,
   leaving one copy. The later approval record fills the source's canonical-path
   field and changes approval metadata; original technical content is preserved.
3. **Local path and cleanliness.** Section 9.1 reports an earlier clone path
   without `Desktop` and a clean tree. The actual checkout includes `Desktop`
   and began with the source untracked. Prior setup observations are historical;
   current evidence is recorded separately in the [baseline](../engineering-log/FOUNDATION_BASELINE.md).
4. **Complete blueprint versus foundation scope.** Every directory is preserved.
   The named application modules, Dockerfiles, package manifests, build files,
   and six future workflow filenames describe target state. They are deferred
   under sections 8, 8.1, and 15 rather than turned into fake modules or runnable
   configuration outside authorized 2B-2E backend work. OPEN-14 is partially decided;
   OPEN-17 remains unresolved.
5. **Candidate names versus commitments.** Provider-specific adapter filenames in
   the target tree do not select providers. Section 7's agreed technologies are
   distinguished from proposed cloud/checkpoint options, optional Redis/LiteLLM,
   deferred retrieval, and open provider/observability choices.

No missing decision prevents the authorized directory/document scaffold. Later
implementation must resolve the relevant open items with explicit specifications
and evidence. This task introduces no new product requirements or benchmarks.
