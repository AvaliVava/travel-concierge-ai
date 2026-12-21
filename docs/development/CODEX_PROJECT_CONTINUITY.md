# Travel Concierge AI: permanent Codex project continuity

Updated: **2026-12-21**. Purpose: repository-grounded continuity and accurate owner
authorization records, not independent authority for implementation, providers,
production or Git publication. Future sessions should use these
linked records rather than require old ChatGPT conversations as a context relay.

## 1. Start here: checkpoint and actual authority

- Repository: `AvaliVava/travel-concierge-ai`; local checkout
  `C:/Users/VaVa/Desktop/travel-concierge-ai`.
- Accepted merged baseline: PR #8, main merge
  `21a348ff314f5aca5d0cfce5092fd7ffb5601198`; parents
  `7b37e487b147536db017ce02505f760fb566e5b1` and
  `07b3f570b3e4bfdfbdd28913fe17d6d275f73665`. Local main synchronization was
  verified; this is a dated baseline, not a claim that a future checkout matches.
- Current documentation branch: `docs/milestone-3e-account-ownership-contracts`,
  based on that merge. After the six-path documentation reconciliation, the owner
  explicitly approved the reconciled 3E backend contracts, backend-first two-revision
  sequence and browser-custody deferral on **2026-12-21**. The subsequent permanent
  readiness-rule task authorizes finalizing, staging, committing and pushing only
  the six documentation paths listed below on this existing branch. The owner
  personally creates and merges the documentation PR.
- Next: the backend account-foundation slice in the
  [accepted 3E specification](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md),
  section 7, is **conditionally authorized, not started**: wait for the owner's
  confirmation that the documentation PR is merged and the repository synchronized,
  independently verify that resulting baseline/readiness, then use an appropriately
  scoped new implementation branch. Do not create or switch branches in this task.
  Do not ask again for the already accepted contract/sequence choices or repeat the
  conditional implementation-authorization request after its conditions are met.
  No approved scope for “3D.2d” was established.

### Latest owner authorization — 2026-12-21

The owner's **Next-Step Authorization and Permanent Environment Readiness Rule**
supersedes earlier design-only task wording within this exact scope:

1. **Current publication:** finalize and publish only these six documentation files:
   [AGENTS.md](../../AGENTS.md),
   [December 3 report](../decisions/historical-3b/Milestone_3B_Proposed_Design_2026-12-03.md),
   [December 4 addendum](../decisions/historical-3b/Milestone_3B_Final_Design_Addendum_2026-12-04.md),
   [source provenance](../decisions/historical-3b/SOURCE_PROVENANCE.json), this continuity
   reference and the [3E specification](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md).
   Preserve historical source bytes. Stage with an explicit path list; one local
   documentation commit and a normal push are authorized after verification.
   Supply a PR-creation link, not a claim that Codex created a PR. No unrelated Git
   operations, automatic synchronization, force push or application edits.
2. **Conditional backend execution:** after the owner's merge/synchronization
   confirmation and independent preflight, implement accounts bound to verified
   issuer/subject, the first forward-only accounts migration, explicit bootstrap/read,
   required scopes/validation/grants/readiness, unit/isolated integration tests and
   implementation evidence. No ownership table/enforcement, browser credential
   forwarding, real Keycloak integration or payment work. A suitable branch name
   is `feat/milestone-3e-account-foundation`; verify the synchronized baseline and
   branch availability before creating it under this conditional authority.
3. **Database boundary for that future checkpoint:** tests and migrations may use
   clearly isolated disposable development/test databases after verified allocation
   intent, OID, ownership, marker and cluster identity. Existing persistent, shared,
   staging and production databases remain protected and need separate authority.
   Preserve all previous allocations; disposable does not imply deletion permission.
4. **Separate future Git gate:** no staging, commit, push or PR is authorized for
   backend implementation. The current six-file publication permission cannot be
   reused for backend changes. Provider activation, dependency installation and
   other consequential operations still require applicable scoped authorization.

The earlier approval record inside the specification records its design-decision
scope at that time; this later conditional execution/publication grant does not
retroactively change the historical sources or imply implementation has begun.

Always recheck branch, HEAD, index, conflicts and actual working-tree status.
Preserve authorized untracked work; do not reset, clean or overwrite it to match
an expected state. Stop on unexplained discrepancies. Historical commands are
reference evidence, not instructions to execute now.

### Authority hierarchy

1. Latest explicit owner authorization/decision establishes current scope.
2. [Foundation Specification](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
   [AGENTS.md](../../AGENTS.md), [ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
   [ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md) and
   [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md)
   establish standing and accepted local direction. Report conflicts explicitly.
3. Accepted scoped contracts and dated engineering evidence establish what was
   actually implemented and verified, subject to their stated limitations.
4. Historical proposals and unapproved drafts are design inputs, not approvals.
   A retained draft filename does not override a later explicit, dated acceptance.

ADR-0003's shorthand reference to an approved 3B report must not be read as proof
that every original field/endpoint was individually approved. The transition
handoff explicitly distinguishes bounded accepted direction from historical
proposals. Later accepted implementation contracts supersede conflicting proposals.
Do not reopen accepted work merely because an older report differs.

Older 3C-only scope/branch statements remain in some governance summaries.
Their historical context does not override later explicit tasks and merged records.
This continuity file itself cannot authorize broader work or confer approval.

## 2. Current implementation versus evidence and deferred work

| Area | Implemented / recorded evidence | Remaining limit |
| --- | --- | --- |
| Milestone 2 | FastAPI factory, PostgreSQL, original migration, synthetic draft persistence, readiness and tests; [final report](../engineering-log/MILESTONE_2F_VERIFICATION_DRAFT.md) | Local synthetic scope; historical stale-lock negative checks remain inconclusive |
| 3C | Static customer Next.js shell, packaging and contract export; [baseline](../engineering-log/MILESTONE_3C_BASELINE.md) | Account/trip UI is not a working business client |
| 3D.1 | Offline RS256 principal/scopes and sanitized API errors; [contract](API_IDENTITY_BOUNDARY.md), [baseline](../engineering-log/MILESTONE_3D1_BASELINE.md) | No persisted accounts, runtime API JWKS/rotation or protected trip routes |
| 3D.2a | Identity-only JWE/config/cookie foundation, including L1/L2 closure; [contract](BFF_SESSION_FOUNDATION.md), [baseline](../engineering-log/MILESTONE_3D2A_BASELINE.md) | No provider token custody or immediate copied-cookie revocation |
| 3D.2b | Same-store OIDC transactions, including A1/A2 closure; [contract](OIDC_TRANSACTION_SECURITY.md), [baseline](../engineering-log/MILESTONE_3D2B_BASELINE.md) | Process-local guarantees, not distributed replay protection |
| 3D.2c offline | Protocol/controllers and A1/A2/A3 closure; [contract](OIDC_AUTHENTICATION_ROUTES.md), [baseline](../engineering-log/MILESTONE_3D2C_BASELINE.md) | Older route-disabled text describes the offline phase, not the subsequent integration |
| 3D.2c route integration | Local Next handlers, logging controls and demonstrated owner topology; [contract](LOCAL_AUTH_ROUTE_INTEGRATION.md), [baseline](../engineering-log/MILESTONE_3D2C_ROUTE_INTEGRATION_BASELINE.md) | Synthetic loopback provider only; no real Keycloak/browser/TLS or production acceptance |
| 3E | Backend account/ownership design and two-revision sequence accepted 2026-12-21; browser token custody explicitly deferred | Account foundation conditionally authorized after documentation merge/synchronization; no account tables, bootstrap, ownership enforcement or business forwarding implemented |
| 3F / 3G | Existing planned provider/browser acceptance and combined review gates | Not started/verified by these documentation tasks |

The latest route-integration record reports 389 server, 16 component and 353
Python passes and synthetic HTTP/mutation checks. These are attributed historical
results, not tests rerun by this continuity update. Do not treat an implementation
report as independent verification of itself; follow its linked evidence and limits.

Nothing is production-ready. The Milestone 3 gate remains users signing in and
managing only permitted records; current anonymous synthetic trip routes do not
satisfy that customer authorization gate.

## 3. Binding local boundaries

- Preserve modular monorepo/API/domain/security/database ownership. FastAPI is
  the business API; Next.js is not a PostgreSQL client or ownership authority.
- Local Keycloak direction and scope vocabulary are accepted in ADR-0003:
  `openid`, `account:bootstrap`, `account:read`, `trips:create`, `trips:read`.
  `openid` is protocol-only, not business permission. Production provider stays open.
- API identity remains its exact accepted RS256 profile, issuer/audience/client
  binding, signed access-token purpose, strict claims and exact permissions.
  Claim lifetime is at most 300 seconds; configured clock allowance is 0–30 seconds.
  Unknown keys reject; verifier/configuration/programming failures are not 401.
- Existing API errors are `authentication_required` (401 with Bearer challenge)
  and `permission_denied` (403). Current internal/key-provider configuration errors
  retain sanitized 500 behavior. A future runtime JWKS outage contract needs its
  own reviewed implementation; old proposed 503 behavior is not already present.
- Browser sessions remain identity-only version-1 `dir` + `A256GCM` JWE, at most
  300 seconds, zero expiry tolerance, no refresh and a 3,800-byte value budget.
  Provider access/ID/refresh tokens never enter that payload. API tolerance does
  not extend browser-session expiry.
- Accepted cookie policy is HttpOnly, SameSite=Lax, Path=/, no Domain, Secure for
  HTTPS and an explicitly limited literal-loopback HTTP exception. Callback cookie
  handling deliberately avoids deleting a newer flow's binding. Local logout is
  not copied-cookie/bearer revocation or termination of provider SSO.
- Current BFF requests only `openid` and discards provider tokens. No account API
  bootstrap occurs in its callback. An ID token, browser cookie or inferred identity
  header is not a valid FastAPI bearer credential.
- The route integration is directly accessed loopback, single serving owner/process.
  No replicas, shared transaction store, serverless, proxy deployment or arbitrary
  worker-sharing guarantee is approved. Configuration invalidation/restart fail closed.
- Approved account direction: unique trusted issuer/subject to internal UUID,
  explicit bootstrap, no email linking/reactivation; separate ownership association,
  unchanged/unbound legacy drafts, atomic writes and SQL ownership filters.
- Authentication/scope verification performs no SQL; the use case begins the
  transaction before account lookup and commits before success. This is supported
  by ADR-0002 and recovered addendum section 4D, not a new authentication system.

## 4. Recovered 3B sources and approval reconciliation

Historical references retained **byte-for-byte unchanged**:

- [December 3 proposed design](../decisions/historical-3b/Milestone_3B_Proposed_Design_2026-12-03.md),
  35,604 bytes, SHA-256
  `b759156e51712306141eecf0b00daf48f5faf21d89fed91123924ce2a68f727e`.
- [December 4 final addendum](../decisions/historical-3b/Milestone_3B_Final_Design_Addendum_2026-12-04.md),
  18,715 bytes, SHA-256
  `c3d7d29685d5cc69fed2bfdc64c637135f1f3fa684a9da16a1ed5dad147d0c00`.
- [SOURCE_PROVENANCE.json](../decisions/historical-3b/SOURCE_PROVENANCE.json),
  SHA-256 `b962f0fb40501075eb3d51d62c786815badceeed8fe8a2768066aa1a0d288f1c`.

These report digests identify the unchanged original LF bytes retained in Git.
Git checkout settings can convert line endings: check canonical Git blob bytes
separately from working-tree bytes and report any conversion. Do not silently
replace provenance hashes with hashes of a normalized checkout.

Source package: `TravelConcierge_Codex_Transition_20261220.zip`, SHA-256
`32a15c5a9249d61cb33090992402f2a524fedc83f83a4befcbc5d749cf250b16`.
Its six checksum entries and exact scope were verified in the read-only
reconciliation; loose reports matched the ZIP entries. The package index itself
is not imported because its other one-time handoff/task files are not imported.

The provenance describes extraction from the first Markdown report heading to
the end of earlier uploads, excluding terminal-transcript prefixes. Earlier raw
uploads and the extraction process were not independently reverified. Recorded
raw-upload hashes are metadata, not a claim those full original files are here.
Checksums establish supplied-byte identities, not authorship or owner approval.
Historical pricing/research and old verification counts remain dated claims;
they are not refreshed provider recommendations or new execution evidence.

Classification: **A** accepted/binding; **B** historical proposal not individually
proven approved; **C** later supported clarification/supersession; **D** pending choice.

| Topic / historical section | Reconciliation |
| --- | --- |
| Report sections 2–4; addendum 2/6 | **A:** bounded local Keycloak, npm/customer scope, independent API authority and self-owned synthetic create/list/view are recorded in ADR-0003; production selection and broad MVP remain open. |
| Report section 7 / addendum 4A | **B → A (new 3E decision, 2026-12-21):** `/api/v1/accounts`, `/api/v1/me`, `{id}` selected over the initial draft's `/account/bootstrap`, `/account`, `{id, created_at}`. This is not retroactive approval of the report. |
| Report section 8 | **B → A (new 3E decision):** `active`, issuer limit 512 and association `trip_id` selected over `disabled_at`, 2,048 and `trip_draft_id`. Non-reactivation and exact identity binding remain **A** invariants. |
| Report section 7 | **B → A (new 3E decision):** offset/limit 1–50/recent-first selected over keyset/1–100/UUID order, without an unsupported optimization claim. |
| Report section 8 / addendum 4E | **A:** forward-only safety, one head, preserved initial revision and new owned targets. **A (new 3E decision):** two sequential revisions, accounts then ownership, instead of the historical single-revision proposal. Execution of each slice is separately gated. |
| Addendum 4D / ADR-0002 | **A/C:** transaction begin before account lookup; repository flushes, use-case commit. Recovery confirms the recent clarification rather than inventing a new policy. |
| Report section 7 / addendum 4B | **A/C:** retain later accepted API authentication codes and internal-failure handling, not older spellings. **A (new 3E decision):** missing account uses 403 `account_required`, disabled uses `permission_denied`, with the framework-native mixed-invalid request policy in the accepted specification. Future tests must establish it. |
| Report section 5 / addendum 4C | **A/C:** later accepted identity-only JWE supersedes the historical token-in-cookie proposal. **D:** future business credential handoff; a new custody store or payload version is not selected. |
| Report section 5 / current session/controller contracts | **A/C:** accepted Lax cookies, fixed destinations and callback-cookie non-deletion supersede conflicting older proposals. Provider logout and immediate replay prevention are not implemented. |
| Report section 8 / draft cutover gate | **A** invariant: no public access to owned data; readiness alone does not secure an old anonymous API. **D:** explicit 3E route transition/implementation authorization. |
| Report section 10, E1–E7 | Historical proposed acceptance labels are traced in the accepted 3E plan to one head/assets, uniqueness, atomicity, ownership, legacy preservation, readiness/grants and new allocations. They are not passing 3E test results or proof of blanket historical approval. |

The unavailable-3B-source gate is resolved. No owner needs to reapprove the fact
of source recovery or redo the provider comparison. The selected backend contracts
are now approved through a new dated owner decision; routine helper/constraint
naming follows existing conventions. Browser credential custody remains unresolved.

## 5. Owner-approved 3E defaults and remaining gates

The [3E specification sections 1.3–1.4](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md)
record the detailed bundle and explicit owner acceptance on **2026-12-21**, following
the owner's reply **“yes i approve”** to the three-part recommendation below.
The existing draft filename is retained; its dated internal status governs.
This new 3E decision does not approve every historical 3B proposal.

1. **Accepted account/API contract:** original routes, `{id}`, `active`, issuer limit 512,
   `trip_id`, offset 1–50/recent-first; existing accepted auth error codes, new
   `account_required` for unprovisioned callers and the specified framework-native
   mixed-invalid request behavior. The first draft's extra timestamp/limits/keyset
   alternatives remain unselected. None of these future routes is implemented.
2. **Accepted backend-first sequence:** independently bounded
   accounts-only then association/ownership work, each with exact head/schema/
   grant/readiness rules and fresh targets. This two-revision choice departs from
   the original proposal; the owner selected it, not an inference from “one head.”
   Account-foundation execution now has the conditional authorization in section 1;
   ownership execution remains separately unauthorized. Both need independent review.
3. **Explicitly deferred browser/API handoff:** no forwarding during backend-only work. Separate server-private
   bounded token custody is a candidate, not a selected design. Any adoption needs
   trusted session/token identity binding, lifetime/capacity/cleanup/runtime policy
   and separate authorization. Never forward ID tokens/cookies as API credentials.

Owner selection of production identity is not a prerequisite for the bounded
offline backend design. Real realm/client/audience/scopes, API trusted-key source,
rotation/outage handling and browser acceptance remain separately gated in 3F.
The next conditionally authorized execution covers only the backend account
foundation: accounts/explicit bootstrap/read, the first forward revision and its
grants/readiness/tests. It excludes ownership, browser forwarding, provider
activation and a token store. Record and verify exact fresh disposable database
allocations within that authority; establish authorized retained/independent-backup
evidence destinations before consequential live verification (E-DEC-05). Do not
reuse a protected database or evidence collection. If an actual destination or
permission is missing, apply the intervention procedure in section 8 rather than
assuming availability or asking the owner to repeat an already satisfied setup.
The current documentation publication performs none of those implementation operations.

All 17 OPEN identifiers remain. OPEN-02 is narrowed only locally; OPEN-14 only
for accepted Python/customer conventions; OPEN-15 only for bounded synthetic
scope; OPEN-16 does not grant family/delegated/payer or production revocation policy.

## 6. Protected assets, evidence and verification discipline

- Preserve original revision `20261201_0001`, existing synthetic rows/allocations,
  PostgreSQL container/volume and previous milestone evidence. No automatic
  downgrade/deletion; recorded target purpose/OID/owner/marker/cluster precede DDL.
- Preserve accepted authentication modules/contracts and dependency locks unless
  a later explicitly scoped change requires review. Existing baseline tools are
  Node 26.14.0/npm 11.21.3 and Python 3.11.9; exact package pins are in the actual
  manifests/locks. Do not replace protected environments or assume current
  installation health from a historical version record.
- Follow [EVIDENCE_PRESERVATION.md](EVIDENCE_PRESERVATION.md): stable retained
  destinations and independent backup plans before consequential verification;
  explicit allowlists, privacy screening, SHA-256 manifests/readback and restore
  checks. Never overwrite an earlier collection or call reproduced results originals.
- Historical external-audit loss: 7,339 missing files including 78 substantive
  records; timing/cause unknown, execution provenance incomplete. Owner-qualified
  acceptance does not recover those records. Recovered 3B design context is a
  separate matter from that audit-evidence loss.
- Primary retained collection:
  `C:/Users/VaVa/Documents/TravelConciergeEvidence/3d2c-route-integration/2026-12-20-001/`.
  Its accepted payload set is 214 A / 43 B / 5 C = 262, plus 7 administration files.
  Original/downloaded archive sizes were 1,204,369 bytes, matching SHA-256
  `0149e50306f6e1916c965cc3410c3930cac0607ba024697e5ad0d6daf580273a`.
  Local restoration verified 269 files and 268 checksum entries. These are
  attributed prior results, not repeated in this update. Google Drive placement
  is owner-reported; remote permissions, retention and encryption settings were
  not independently inspected. See the integration baseline's final preservation section.

Use synthetic data and approved targets. Do not read secret values, include private
keys/connection URLs in prompts or logs, or execute historical harnesses simply
because their paths are documented. Report absent/failed/unrun evidence honestly.

## 7. Actual Git workflow and keeping the repository self-sufficient

- Owner authorization is operation-specific: permission for a design, audit,
  staging, commit or push does not grant the next operation or a later milestone.
- Codex may perform only the Git action explicitly authorized by the current task.
  No inferred cleanup, force push, reset, rebase, branch deletion or publication.
- **The owner personally creates and merges GitHub pull requests.** Do not invoke
  a PR-creation/merge tool unless a later explicit owner instruction changes that
  workflow. The current task authorizes staging, one commit and a normal push of
  the six documentation paths only; PR creation and merge remain owner actions.
- After future authorized checkpoints, update this reference's dated checkpoint,
  accepted decision links, implementation/verification status, pending choices
  and limitations as part of normal documentation work. Preserve historical
  reports; append dated evidence rather than retroactively rewrite past outcomes.
- Record consequential owner approvals in repository-controlled decision/spec
  records with actual scope/date. Do not promote an assistant recommendation,
  historical proposal or successful test into owner approval.
- Review current source and exact accepted contracts before implementation; use
  linked provenance/reconciliation instead of asking ChatGPT to reconstruct the
  project. Ask the owner only for genuinely unresolved decisions or new authority.

## 8. Permanent environment-readiness and intervention procedure

Before **each implementation checkpoint**, independently inspect required tools,
versions, service health, configuration availability, permissions and external
dependencies. Docker Desktop, PostgreSQL, credentials, identity providers and cloud
infrastructure are checked only where relevant and authorized. Do not assume a
service is unavailable, or infer readiness from an installed tool or an old report.
Inspect credential presence/permissions without printing or requesting secret values.

Perform capable, authorized operations directly; do not delegate routine executable
work back to the owner. When an actual prerequisite needs owner action, proactively
report this exact structure:

1. **Action required:** the precise action the owner must take.
2. **Reason:** why the checkpoint depends on it and what was actually observed.
3. **Instructions:** clear steps suitable for the owner's Windows environment;
   never ask for passwords, keys or tokens in chat.
4. **Verification:** the independent check Codex will use after completion.
5. **Impact:** which dependent work is blocked and what authorized work can continue.

Once satisfied, verify independently and resume within the existing authorization;
do not request the same configuration or approval again. Do not bypass prerequisites,
install software, modify protected databases, provision cloud resources, incur
charges or perform other consequential operations beyond scope. A service start,
install or migration is not authorized merely because a readiness check needs it.
Keep actual checks, blockers, satisfied prerequisites, verification and limitations
in the relevant checkpoint record and update this continuity reference after each
authorized checkpoint. Record no credential values. Follow the
[evidence-preservation policy](EVIDENCE_PRESERVATION.md) before consequential tests.

**Current readiness boundary:** this documentation task verified Git/PowerShell and
used the existing isolated Python tooling for static checks; it does not establish
current Docker, PostgreSQL, credential or identity-provider readiness. No such
service check or activation is needed for the six-file documentation publication.
The future backend checkpoint must inspect its actual prerequisites after the
merge/synchronization gate; do not ask the owner to start services speculatively.

This update records the owner's 3E design acceptance, conditional account-foundation
authority and permanent readiness rule. It does not implement accounts/ownership
or advance to 3F/3G. Production identity and integration/custody decisions stay open.
