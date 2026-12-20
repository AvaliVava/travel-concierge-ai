# Milestone 3D.2c - local route integration baseline

Recorded 2026-12-19. **Implemented and locally verified; pending independent
review and owner acceptance. Not production authentication.**

## Authority and starting source

Owner task: remaining 3D.2c local Next.js route integration, with logging and owner
gates before repository routes. Repository AvaliVava/travel-concierge-ai, branch
`feat/milestone-3d2c-route-integration`, HEAD
`7b37e487b147536db017ce02505f760fb566e5b1`. Initial index/working tree clean,
no conflicts; 247 Git-visible files. The accepted closure snapshot matched after
accounting for CRLF checkout normalization in the 12 newly committed files; no
semantic source difference. The failed initial raw-hash comparison is not treated
as a content change or silently overwritten snapshot.

Read repository instructions, complete Foundation, ADR-0003, accepted authentication
contracts/baselines, actual modules/tests, previous logs/probes and closure evidence.
The later task supersedes historical activation restrictions only within its
bounded local authority. [Local integration contract](../development/LOCAL_AUTH_ROUTE_INTEGRATION.md)
describes the resulting profile. Previous milestone baselines and audit records
remain unchanged, including the original logging/runtime limitations at that time.

## Exact implementation inventory

Modified:

- [next.config.ts](../../apps/web/next.config.ts): documented development request-log suppression; ordinary errors remain enabled.
- [inert.test.ts](../../apps/web/tests/server/inert.test.ts): extend guarded imports from 11 to 13 modules.

New:

- [local-route-adapter.server.ts](../../apps/web/src/lib/auth/local-route-adapter.server.ts): explicit trusted configuration, one owner, configuration binding and sanitized boundary.
- [local-route-entry.server.ts](../../apps/web/src/lib/auth/local-route-entry.server.ts): request-time environment boundary and process-private registry.
- [auth/[action]/route.ts](../../apps/web/src/app/auth/[action]/route.ts): thin Node/force-dynamic delegation of all methods.
- [local-routes.test.ts](../../apps/web/tests/server/local-routes.test.ts): 22 focused offline cases.
- [LOCAL_AUTH_ROUTE_INTEGRATION.md](../development/LOCAL_AUTH_ROUTE_INTEGRATION.md): configuration, security and supported-topology contract.
- This separate engineering record.

No dependency changes, accounts, API forwarding, session-format change or shared
transaction storage. The accepted 3D.1/3D.2a/3D.2b and offline 3D.2c production
modules are unchanged. Only the separate local integration files own configuration.

## Gate evidence before repository route creation

Official Next logging documentation and installed Next 16.5.0 logger/types support
`logging.incomingRequests: false`. A disposable candidate, not repository routes,
first tested this policy and explicit adapter ownership against an actual local
Next server with a synthetic HTTP provider.

| Gate | Development | Production-start |
| --- | --- | --- |
| Same owner/PID for login and callback | Passed; exactly one allocation | Passed; exactly one allocation |
| Successful callback / replay | 303 / 400 | 303 / 400 |
| Two competing callbacks | 303 and 400, exactly one exchange | Same |
| Configuration change then restoration | 503, closed and poisoned; no replacement | Same |
| Pending transaction after process restart | 400 with a different serving PID | Same |
| Code/state/credential canaries in captured logs | Zero matches, including restart capture | Zero matches, including restart capture |
| Ordinary error diagnostic remains visible | Passed | Passed |

The serving PID comparison was made in disposable proof headers, not inferred
from build-worker counts. Repository routes expose no proof headers. Gate process
records and sanitized logs are under the new ignored evidence directory:
`tmp/milestone-3d2c-route-integration/`. Development completed in retry2; the
production build initially failed strict typing and was completed in retry3.
Only after both gates passed were the repository adapters/routes added.

The profile is one directly accessed loopback Next Node listener and one bundle.
The versioned global registry provides same-process retention, not a shared store
or proof about arbitrary Next workers. Known cluster/cloud/PM2 markers fail closed;
arbitrary replicas/serverless/proxies remain unsupported and unverified. JSON
changes close and poison the owner rather than replacing it or restoring pending
transactions. A restart deliberately loses transaction state.

## Actual route HTTP security checks

Final actual-route runs covered both `next dev` and `next start` with a new synthetic
loopback-only provider. Native transport performed real HTTP token exchange and
JWKS retrieval; real RSA signing/signature verification was not bypassed. Provider
fixtures enforce client credentials, redirect URI, one-use codes and S256.

Each mode passed normal login/session flow, replay, concurrent callback one-winner
behavior and restart invalidation, plus these 15 named cases:

1. Wrong canonical state; original transaction remains usable.
2. Missing state; original transaction remains usable.
3. Another canonical browser binding; original transaction remains usable.
4. Duplicate callback state; no exchange, then valid original callback.
5. Duplicate transaction cookie; no exchange, then valid original callback.
6. Invalid ID-token signature with otherwise-valid claims.
7. Incorrect signed nonce.
8. Incorrect signed issuer.
9. Incorrect signed audience.
10. Missing login Origin.
11. Foreign login Origin.
12. Wrong canonical session-bound logout CSRF.
13. Foreign logout Origin with otherwise-valid CSRF.
14. Successful logout with matching cookie deletion attributes and fixed redirect.
15. Expired transaction with a controlled monotonic-clock advance and no exchange.

Signed negatives follow successful real HTTP controls; each changes only its
intended signed property. Failed authentication issues no session, consumes the
exchange transaction terminally and rejects replay without a second exchange.
Input-correlation failures preserve the valid transaction. Cookie headers have
HttpOnly/Lax/Path=/, no Domain, a 300-second session lifetime and correct local-HTTP
transport behavior. No provider credentials or tokens enter the application session.

Expiry used a narrowly documented clock hook in the **disposable copy only**:
the native monotonic-clock input was offset on a fixture request, without changing
signature, nonce, PKCE or store validation. It is not a five-minute wall-clock
benchmark. Hook hashes are in http-fixture-shims.json. The hook and ordinary-error
fixture route were removed before final source comparison/regressions/build.
No repository route accepts that fixture header or exposes test-control endpoints.

Final results are in final-actual-http-results.json and four final sanitized
dev/start/restart captures: zero canary matches, ordinary error diagnostics visible.
Canaries include client/session secrets, valid/invalid state and binding, codes,
session values, CSRF and synthetic discarded access/refresh-token markers.
No real provider, browser, customer account or credentials were used.

## Mutation and negative-test quality

Only disposable-copy mutations were run; original source and historical evidence
were never weakened. Three controls were detected and restored:

| Mutation | Intended observed result |
| --- | --- |
| Remove configuration fingerprint enforcement | One targeted assertion fails: 200 instead of required 503 |
| Log the raw Error instead of fixed diagnostic | One targeted redaction assertion fails on synthetic callback canary |
| Re-enable incoming development request logging | Harmless callback canary appears and the log scan detects it |

The redaction test uses Node console formatting, not JSON serialization that
would hide non-enumerable Error.message. The logging mutation is an expected
negative-control exposure with its persisted capture sanitized, not a passing
secure configuration. Earlier accepted algorithm/nonce/size mutation suites were
not unnecessarily repeated.

## Complete verification

Pinned runtime: Node 26.14.0, npm 11.21.3, Python 3.11.9, Next 16.5.0. No install,
upgrade or registry resolution. Existing dependencies were copied byte-for-byte
into a new isolated workspace; caches/output do not touch protected environments.

| Check | Actual final result |
| --- | --- |
| Full server suite | 389 passed, zero skipped; 367 preserved cases plus 22 new cases |
| Frontend components | 16 passed, zero skipped |
| Python offline regressions | 353 passed, zero skipped; existing Starlette/HTTPX warning |
| Strict TypeScript | Exit 0 |
| ESLint, max warnings zero | Exit 0 |
| Normal production build | Exit 0; /auth/[action] is the only new application route |
| Client-import probe | Expected build exit 1 with server-only/Client Component diagnostics; fixture removed |
| Inert imports | 13 modules, guarded in an isolated child; no application environment/file/network/crypto initialization |

Exact absolute commands/cwd/exits, logs and JUnit files are retained under the new
ignored evidence directory. Command forms executed from repository root:

```powershell
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py preflight
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/prepare-gates.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/gates.py --retry2
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/gates.py --start-only
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py sync
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/prepare-http.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/gates.py --actual --final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/mutations.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run server server-verified
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run component components-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run python python-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run typecheck typecheck-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run lint lint-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/boundary.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-route-integration/check.py run build build-final
```

The local HTTP harness/provider are retained as ignored evidence, not installed
services or a claimed portable CI/browser suite. Include those scripts/results
with independent-review materials. Original probe/evidence files were not reused
as output destinations or modified to manufacture current results.

## Failures and bounded corrections

- The first disposable candidate supplied fractional performance.now() values to
  an integer-millisecond store and login returned 500. Corrected the new adapter
  input with Math.floor; the accepted store was not changed. That attempt did not
  retain a full server log; its failed command/output is not positive gate evidence.
- The candidate production build found a possibly-undefined runtime type inside
  a closure. A stable local created-runtime reference corrected narrowing; no
  strictness/lint rule was disabled.
- The first new offline adapter controls omitted the mandatory Host header and
  correctly received 400 instead of 200. Fixed the valid test request, not the
  production bridge. These failed records remain beside final passing results.

## Preservation, limits and handoff

Final foundation, Markdown-link, limited credential-pattern, whitespace, source
inventory and preservation records are retained separately. The expected change
set is two modified/six new files; all other merged source, accepted primitives,
historical baselines, dependencies, lockfiles, original migrations, API contracts,
all 17 OPEN rows, earlier verification artifacts and protected environments remain
unchanged within the repository-local comparisons. The separate external audit
comparison has the unresolved gap described below; complete historical artifact
preservation is not asserted. All owned synthetic-provider/Next process trees were stopped; no
unrelated container, database, cloud service or provider was accessed.

Local authentication routes are now wired behind explicit fail-closed local
configuration. The previous holds are satisfied only for the measured direct,
single-owner loopback profile. No unsupported multi-process/replica/serverless
safety, external proxy/telemetry logging policy, real browser/TLS or Keycloak
interoperability follows. Copied-cookie replay, overlapping-flow/logout limitations
and static account UI remain. No accounts, ownership, business token forwarding,
booking, payment, production deployment or 3D.2d work is included.

### Unresolved external audit evidence gap

The strict final preservation command stopped on its external-audit assertion.
The older external workspace
`C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-zI2ToN/d2c-audit-20261219`
contained 12529 files compared with 19868 in the accepted closure's recorded map:
7339 missing, zero added and zero changed among surviving files. Missing paths
include independent-build, component, mutation and preservation records as well
as helpers and dependency/cache files. This is not dismissed as cache-only loss.

No current task operation wrote to or deleted from that workspace. Its exact
contents were not independently snapshotted at this task's start, so the loss's
timing/cause is unestablished; no housekeeping explanation or task attribution is
claimed as fact. Surviving files were not repaired or overwritten. No missing
evidence was reconstructed from current tests or historical claims.

The repository-local original implementation/closure trees and protected
environments passed before that assertion. Current route verification remains
fresh evidence for its own source, not a replacement for the missing original
audit records. Exact missing paths are recorded in the new
external-audit-discrepancy.json. The final qualified preservation record retains
this failed strict comparison instead of silently treating it as a clean pass.

**Assessment: local synthetic route implementation and functional verification
are technically complete for the measured profile, but unqualified preservation
handoff/acceptance is blocked by the historical external-evidence gap.** Submit
for independent review with that qualification and obtain owner disposition
before staging. This is not production authentication. No staging, commit, push,
PR, merge or later-checkpoint work occurred.

## 2026-12-20 — Qualified historical disposition and local preservation

This appended record preserves the preceding baseline and its historical
qualifications. The owner subsequently approved **qualified acceptance of the
historical evidence-loss incident** and authorized bounded local preservation and
documentation, not another security audit, authentication changes or Git staging.
Handoff v2.0, Section 48 requirements were supplied explicitly in that task and
are recorded in the [evidence-preservation policy](../development/EVIDENCE_PRESERVATION.md).

### Disposition and evidence provenance

- **A — authentic surviving historical evidence:** existing implementation,
  qualification, governing and route-integration records. All 327 direct files
  in the three original implementation/closure/integration directories still
  matched the independent audit's recorded identities before copying.
- **B — current independent verification:** the separate completed route audit's
  results, not recovered originals. Its existing records include 389 server,
  16 component and 353 Python passes. Those suites were **not rerun** here.
- **C — missing historical evidence:** 7,339 files remain historically missing,
  including 78 substantive originals: 7 scripts, 32 manifests/results,
  22 verification/diagnostic logs, 16 JUnit records and 1 adversarial fixture.
  Their historical execution provenance is not fully recoverable. Timing and
  cause remain unestablished; no attribution or reconstruction is asserted.

The owner disposition accepts that historical qualification; it does not declare
the missing records recovered, erase earlier findings or confer production
readiness. New independent execution remains a separate assurance source.

### Actual local preservation

Primary retained collection, created only after confirming the destination was
absent and its existing ancestors were ordinary local directories without
reparse links:

```text
C:/Users/VaVa/Documents/TravelConciergeEvidence/3d2c-route-integration/2026-12-20-001/
```

The new collection has A/B/C subdirectories, MANIFEST.json, OMISSIONS.json,
SCREENING.json, a policy snapshot, README.md, PRESERVATION_RECORD.json and
CHECKSUMS.sha256. Records preserve original source paths, retained relative paths,
sizes, SHA-256 digests, provenance, source-revision context and prior identity
anchors where available. B's new digests are explicitly preservation-time hashes,
not retrospectively claimed execution-time anchors.

| Category | Retained files | Meaning |
| --- | --- | --- |
| A | 214 | Authentic existing records, including five governing/engineering snapshots |
| B | 43 | Existing independent verification records retained without alteration |
| C | 5 | Four authentic inventory/reconciliation records and one newly authored record of the owner's explicit disposition |
| Payload total | 262 | Every file individually manifested and read back |
| Administration | 7 | New preservation metadata/policy/checksum files, not historical audit output |
| Collection total | 269 | Payload plus administration |

The baseline snapshot retained in A is the exact pre-append version of this
document; it intentionally predates this preservation section. No standalone
historical audit report was invented from the conversation.

Integrity anchors for this collection:

```text
MANIFEST.json SHA-256
ad9fd8cf230bcbf790c3b3ad39526c403360e55a525aedb998dadd41b3820e76

CHECKSUMS.sha256 SHA-256
869db505d54e0ff802f3bd37b6fc9ecce6c5e35637f1dbac309a38a92061a376
```

The checksum index covers the other 268 files. Its own hash is anchored here,
not falsely included in a self-referential manifest.

### Privacy exclusions and original-record preservation

Selection used an explicit substantive-record allowlist, not recursive copying.
Of 381 direct files across the four known original evidence directories,
121 were outside that allowlist and four additional outputs were excluded after
screening. Nested environments, dependencies, caches, generated secret fixtures,
archives and unrelated workspaces were not copied. Every direct omission and
its reason is recorded in OMISSIONS.json; originals remain in place.

The four conservatively excluded negative-control outputs contain callback-query
canary values prohibited by the retention rules:

- tmp/milestone-3d2c-route-integration/mutation-error-redaction.log
- tmp/milestone-3d2c-route-integration/mutation-error-redaction.xml
- tmp/route-integration-independent-audit-20261219/continuation-mutation-raw-error.log
- tmp/route-integration-independent-audit-20261219/continuation-mutation-raw-error.xml

Their original contents were not printed, copied, redacted or overwritten. Safe
mutation-result summaries were retained. If their raw execution detail is needed,
an explicitly authorized, separately identified privacy-safe derivative is a
future decision, not a recovered or altered original. Three other screening
flags were verified as path-to-SHA-256 manifest entries, not credential values.
Pattern screening remains limited evidence, not a comprehensive privacy audit.

### Verification performed for this task

Existing isolated Python 3.11.9 was invoked with -I -B -X utf8. No installation,
protected-environment modification, security-test execution or service access.
New planning/verification records are under the separate ignored directory
tmp/evidence-preservation-20261220; original evidence was not used as an output.

Commands executed from the repository root:

```powershell
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/evidence-preservation-20261220/prepare.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/evidence-preservation-20261220/preserve.py --review
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/evidence-preservation-20261220/preserve.py --copy
```

All three commands exited 0. The copy command used the sandbox approval required
for the explicitly authorized Documents destination. All 262 payload copies
passed independent reopen/readback size and SHA-256 comparison; the checksum
index's 268 entries also passed. Zero hash mismatches or copy failures occurred.
The original 381 direct evidence files were unchanged after copying.

A full payload restoration was performed from the retained copies, not originals,
into the new ignored tmp/evidence-preservation-20261220/restore-check directory.
All 262 restored payloads and five supporting manifest/policy/administrative
files matched their retained identities. This is same-device local restoration
evidence only, **not an independent backup or disaster-recovery guarantee**.

Before writes, branch/HEAD/index and all 253 Git-visible source hashes matched
the completed independent audit's snapshot. Only the three owner-authorized
documentation paths may differ afterward: AGENTS.md, the new preservation policy
and this appended record. No authentication implementation or earlier evidence
is changed by this task. The original external audit directory was not repaired,
rewritten or used as a copy destination.

### Remaining gate

**Local copying, readback and local payload restoration succeeded. Independent
off-device backup is PENDING: no destination or transfer is authorized.**
The collection must not be called fully preserved under Section 48 until a
separately authorized, protected independent backup is copied and verified,
with appropriate restoration evidence and an owner acceptance decision.

Retain the collection and original records until an explicit owner retention
or deletion decision. The smallest next action is approval of the independent
backup destination and bounded copy/readback/restore work. Git staging remains
separately gated. This task introduces no 3D.2d work or broader authentication,
deployment, account, ownership, browser/Keycloak or production-readiness claim.

Final static checks: the repository foundation validator exited 0 (143 blueprint
directories, 9 required documents, 775 local Markdown links, 25 ignore protections
and a limited six-pattern credential scan over 254 Git-visible files). Git
whitespace checks passed. The separate final verifier exited 0: exactly seven
new/three modified paths, no staging/conflicts, unchanged HEAD/index, 251 protected
pre-existing source paths and all 381 direct original evidence files unchanged.
The historical prefix of this baseline remained byte-identical, all 17 OPEN
rows remained unchanged, and all 262 payloads/268 checksum entries were rechecked.
These are preservation/static checks, not rerun security or application suites.

## 2026-12-20 ? Final backup and restoration verification

The completed read-only independent backup-verification report established the
following results. This documentation-only follow-up records that existing
verification; it did not repeat archive hashing, restoration or security tests.
It supersedes the earlier pending-transfer status in this log and the dated
retention-boundary snapshot in the [preservation policy](../development/EVIDENCE_PRESERVATION.md),
without rewriting those historical records or changing the policy's safeguards.

### Independently verified local identities

The original archive at
`C:/Users/VaVa/Documents/TravelConcierge_3D2c_Evidence_20261220.7z`
and the downloaded copy at
`C:/Users/VaVa/Downloads/TravelConcierge_3D2c_Evidence_20261220.7z`
were each **1,204,369 bytes**. Their independently calculated SHA-256 hashes
matched exactly:

```text
0149e50306f6e1916c965cc3410c3930cac0607ba024697e5ad0d6daf580273a
```

The unique restored collection was
`C:/Users/VaVa/Downloads/TravelConciergeBackupRestore/2026-12-20-001/`.
Its relative paths, file sizes and SHA-256 identities matched the authoritative
local collection recorded above:

| Verification | Result |
| --- | --- |
| Authentic surviving evidence (A) | 214 files matched |
| Current independent verification (B) | 43 files matched |
| Historical-loss/disposition records (C) | 5 files matched |
| Manifested payloads | 262/262 matched |
| Administrative files | 7/7 matched |
| Total restored collection | 269/269 matched |
| Checksum entries | 268/268 verified in each collection |
| Missing, unexpected or mismatched files | Zero |

Both the original and restored collections matched these existing anchors:

```text
MANIFEST.json SHA-256
ad9fd8cf230bcbf790c3b3ad39526c403360e55a525aedb998dadd41b3820e76

CHECKSUMS.sha256 SHA-256
869db505d54e0ff802f3bd37b6fc9ecce6c5e35637f1dbac309a38a92061a376
```

The checksum scope remains the 268 files other than the checksum index itself;
its separate anchor is not a self-referential checksum claim. The original
collection remained unchanged. Complete local restoration verification passed.
Preservation-time hashes are not proof of earlier historical test execution.

### Qualifications and staging boundary

The owner reports that upload to a private Google Drive folder, download and
extraction are complete. Independent verification established the local archive
and restored-file identities, **not** Google Drive storage permissions, remote
retention, or the archive's encryption settings. Those were not independently
inspected; no password, Google Drive access or new extraction was needed.

The historical discrepancy remains **7,339 missing files, including 78
substantive audit records unavailable**. Original historical execution provenance
is incomplete, and loss timing/cause remain unestablished. The owner approved
qualified acceptance of this gap for the tested local checkpoint. No missing
record is described as recovered; A/B/C distinctions remain unchanged.

The technical archive-integrity and local-restoration gates passed, with
**off-device placement owner-reported** and remote protection/retention unverified.
This supports a future owner-authorized staging decision under those explicit
qualifications; it is not staging authorization or unqualified historical assurance.
No production authentication, multi-process deployment, subsequent milestone,
Git publication or new implementation is authorized by this verification.
