# Travel Concierge AI: permanent Codex project continuity

Updated: **2026-12-22**. Purpose: repository-grounded continuity and accurate owner
authorization records, not independent authority for implementation, providers,
production or Git publication. Future sessions should use these
linked records rather than require old ChatGPT conversations as a context relay.

**Latest account-evidence backup status (2026-12-22):** local integrity/readback
verification of the owner's reported off-device round trip passed; see section 10.
Earlier pending-backup statements below retain their historical checkpoint status.
Independent security review/owner acceptance and separate Git authority remain
distinct; no staging, commit, push or new implementation is authorized here.

## 1. Start here: checkpoint and actual authority

- Repository: `AvaliVava/travel-concierge-ai`; local checkout
  `C:/Users/VaVa/Desktop/travel-concierge-ai`.
- Accepted merged baseline: documentation PR **#9**, main merge
  `db62f333a393c3832c1161cf5cf3ce21e08da6e5`; parents
  `21a348ff314f5aca5d0cfce5092fd7ffb5601198` (previous PR #8 main) and
  `1dd27cfca50b7dea50f183e4d9cb478e43c451ad` (six-file documentation commit).
  Local main was fast-forwarded to origin/main and verified on 2026-12-21.
- Previous documentation branch: `docs/milestone-3e-account-ownership-contracts`.
  The owner created/merged its PR. Accepted 3E backend contracts, two-revision
  sequence and browser-custody deferral remain unchanged; historical sources
  were not promoted wholesale to approved contracts.
- Current implementation branch: `feat/milestone-3e-account-foundation`, created
  clean from the synchronized PR #9 merge. Account foundation is implemented and
  locally verified, **awaiting independent review; no staging/commit/push/PR**.
  See the [implementation baseline](../engineering-log/MILESTONE_3E_ACCOUNT_FOUNDATION_BASELINE.md)
  and [account contract](ACCOUNT_FOUNDATION.md). No new implementation commit exists.
- The backend account-foundation slice in the
  [accepted 3E specification](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md),
  section 7, was explicitly activated by the owner's **Synchronize Main and Begin
  Milestone 3E** task after documentation merge. That task authorized only account
  persistence, the first migration, bootstrap/read, required controls and isolated
  tests/evidence. Those conditions are satisfied, not pending repeated approval.
  Ownership implementation, browser forwarding, real Keycloak and payments remain
  excluded. Next is independent review and a separate Git decision, not automatic
  ownership implementation or publication.
  No approved scope for “3D.2d” was established.

### Authorization history — 2026-12-21

The documentation publication below is completed through PR #9. The later
**Synchronize Main and Begin Milestone 3E** task authorized the verified fast-forward,
new account branch and bounded implementation described above; its Git boundary
is **no staging, commit, push or PR**. Earlier six-file publication authority
cannot be reused for backend changes.

The owner's **Next-Step Authorization and Permanent Environment Readiness Rule**
supersedes earlier design-only task wording within this exact scope:

1. **Completed documentation publication:** finalize and publish only these six documentation files:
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
| 3E account foundation | Accounts revision 20261221_0002, bootstrap/read, narrow grants/readiness; 405 offline and 27 final fresh PostgreSQL tests locally passed | Awaiting independent review; only new disposable targets migrated, no ownership/list or browser forwarding; separate Git authority and evidence backup pending |
| Remaining 3E | Ownership sequence/design accepted; browser token custody deferred | Ownership implementation and browser integration have not begun and need their separately bounded authority |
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
   alternatives remain unselected. Account bootstrap/read are locally implemented
   and verified; owned-trip create/list/get remain future work.
2. **Accepted backend-first sequence:** independently bounded
   accounts-only then association/ownership work, each with exact head/schema/
   grant/readiness rules and fresh targets. This two-revision choice departs from
   the original proposal; the owner selected it, not an inference from “one head.”
   Account-foundation execution was authorized and is now awaiting independent
   review; ownership execution remains separately unauthorized.
3. **Explicitly deferred browser/API handoff:** no forwarding during backend-only work. Separate server-private
   bounded token custody is a candidate, not a selected design. Any adoption needs
   trusted session/token identity binding, lifetime/capacity/cleanup/runtime policy
   and separate authorization. Never forward ID tokens/cookies as API credentials.

Owner selection of production identity is not a prerequisite for the bounded
offline backend design. Real realm/client/audience/scopes, API trusted-key source,
rotation/outage handling and browser acceptance remain separately gated in 3F.
The account-only execution is now complete locally. It excluded ownership, browser
forwarding, provider activation and a token store. Nine new purpose/OID/owner/marker/
cluster-bound targets were used across three recorded runs; old targets were never
advanced. The stable [new primary evidence collection](../engineering-log/evidence/milestone-3e-account-foundation-20261221/)
was planned before testing; its independent off-device backup is still pending
separate authorization. E-DEC-05's prior-target preservation and evidence handling
requirements remain binding. No old collection was reused or overwritten.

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
  workflow. The earlier six-file documentation commit/push was merged as PR #9.
  The current backend implementation task authorizes no staging, commit, push
  or PR. Its independent review and Git authorization are still pending.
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

**Last readiness evidence (2026-12-21 account checkpoint):** Git/PowerShell,
Python 3.11.9 and local uv 0.13.8 were verified. Docker's Linux engine initially
was unavailable; a supported Desktop startup request reported already running,
then the engine became reachable. The exact original stopped PostgreSQL container
was inspected and started, becoming healthy with the preserved image/volume and
cluster identity. Private configuration was validated without printing values.
The 38-package locked graph was reused offline in new isolated verification
environments; no dependency versions or protected environment installs changed.
No manual action was needed. This dated evidence is not proof of future readiness;
recheck applicable prerequisites before the next authorized implementation task.

This update records completed local account-foundation execution, not completion
of ownership or the Milestone 3 customer gate. No 3F/3G work is authorized by this
record. Production identity and integration/custody decisions stay open.

## 9. Account-foundation qualification closure — 2026-12-22

Following the completed implementation, a second-pass source/evidence review
identified two Low qualifications: R1, omitted account foreign-key/index drift
checks, and R2, insufficient regression coverage for exact identity reads. This
was a follow-up review by the implementation session, not a separate independent
auditor or a new execution of the original suites. The owner then said "ok proceed"
to the bounded corrections. No ownership, provider, dependency-version or Git
publication authority was added.

R1 now checks account foreign keys and approved reflected indexes. R2 now asserts
exact SELECT parameters and successful separate-identity readback/recreated-app
behavior. Current local verification: **416 offline tests and 30 fresh PostgreSQL
tests passed**, with five intended policy mutations detected in disposable module
copies. The original implementation's 405/27 results above remain historical,
not overwritten. The [baseline's appended closure](../engineering-log/MILESTONE_3E_ACCOUNT_FOUNDATION_BASELINE.md#qualification-closure--2026-12-22)
records commands, failed controls, environment recovery, packaging and limits.

The separate [qualification evidence](../engineering-log/evidence/milestone-3e-account-qualification-20261222/)
does not alter the sealed 20261221 collection. New allocations 40970/40971/40972
are retained; no previous allocation was advanced. Independent backup for both
account collections remains pending separate authorization. The branch is still
`feat/milestone-3e-account-foundation` at the PR #9 parent; all changes remain
unstaged/uncommitted. Technical closure is proposed for owner review, not a claim
of independent acceptance, production readiness or full Milestone 3E completion.

## 10. Account-evidence backup verification — 2026-12-22

The owner authorized the local sanitized bundle and reported encrypting,
uploading to private Google Drive, downloading and extracting it. Codex's
read-only local comparison passed; the owner's subsequent "PROCEED" authorizes
recording that result in this document and the
[baseline's backup section](../engineering-log/MILESTONE_3E_ACCOUNT_FOUNDATION_BASELINE.md#account-evidence-backup-verification--2026-12-22),
not staging or publication. Earlier pending-backup notes are historical; the
current result is **verified local content integrity of the owner-reported
off-device round trip**, with the limits below.

- Original encrypted archive:
  `C:/Users/VaVa/Documents/TravelConcierge_3E_AccountEvidence_20261222.7z`.
- Downloaded archive:
  `C:/Users/VaVa/Downloads/TravelConcierge_3E_AccountEvidence_20261222.7z`.
  Both are 122,256 bytes with SHA-256
  `c1164174baa1a58da29c4c934a58a01cd48ba0be987d1e08235dd582a60ba95e`.
- Restored outer folder: `C:/Users/VaVa/Downloads/TC3E/HANDOFF`, 4/4 files matched.
  Its 155,687-byte inner ZIP has SHA-256
  `b7e1dc78b5d5ff92534dcd14d3c4bd47614d2d1ba4e46d765818c8bb9676c5fe`.
- All 111 ZIP members were read/decompressed and verified in memory: 108 original
  evidence files plus three packaging records. Bundle manifest: 108/108;
  checksums: 110/110; zero missing, extra or mismatched files. No separate inner
  disk extraction was performed during downloaded-backup verification. Earlier
  local packaging did verify a 111-file disk restore of the identical inner ZIP.
- The 43-file implementation and 65-file qualification collections, their
  manifests and checksum anchors remain unchanged. The baseline records the
  complete anchors and verification scope; no sealed evidence was rewritten.

Cloud upload/download and private placement remain owner-reported; Codex did not
access Google Drive or inspect remote permissions/retention or archive encryption
settings. No password was requested/read/stored. The historical 78-record gap
remains unrecovered. This verifies the evidence bytes, not a source-checkout
backup, independent security audit or production/deployment readiness.

The current documentation addendum postdates the verified archive and intentionally
changes only this reference and the engineering baseline relative to the sealed
qualification source snapshot. Preserve that older snapshot as historical evidence;
do not silently reseal it to conceal this expected documentation delta. Application,
migration, dependency, test, OPEN-register and evidence files remain unchanged.
The next Git decision needs explicit operation-specific authorization. No ownership,
browser credential forwarding, Keycloak, 3F/3G or Git publication is started here.
