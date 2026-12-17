# Milestone 3D.2b - offline OIDC transaction security

Recorded: 2026-12-16. Status: **implemented and offline-verified; pending independent review**.
Authority: owner's explicit 3D.2b implementation instruction and approved bounded
readiness decisions; [Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md),
accepted [3D.2a baseline](MILESTONE_3D2A_BASELINE.md) and
[exact transaction contract](../development/OIDC_TRANSACTION_SECURITY.md).
Historical implementation restrictions are not edited or presented as current
authorization. 3D.1/3D.2a remain accepted; their code and L1/L2 history are preserved.

## Starting state and scope

- Repository/remote: AvaliVava/travel-concierge-ai,
  https://github.com/AvaliVava/travel-concierge-ai.git.
- Branch: `feat/milestone-3d2b-oidc-transactions`.
- HEAD: `826ce9a53d0ae21e5d905fe23d9794cdfb43c898` (PR #5 merge).
- **227** tracked files, clean tree/index, no conflicts or unexpected files.
- Starting index SHA-256:
  `049c7b3214bc7ee4719abcd4e7a81ffab327239c38f7015d10e1cc45fead235d`.
- Foundation SHA-256:
  `587a67264e5de587a2e74cd382101f68e15d4c400e70b49f9ead0cd879ec1ac6`.
- Entire Foundation previously read and its unchanged bytes revalidated;
  AGENTS, ADR-0003, accepted session contract/baseline and all server auth modules
  and tests reviewed. The current owner task supersedes historical 3C-only scope.

Approved here: process-local, explicitly injected store and clock, fixed 300s TTL,
128 entries including tombstones, secure independent values, S256, exact bindings,
atomic consumption and offline tests/docs. No new dependency or provider service.
This does not authorize routes, discovery, token exchange, ID-token verification,
application sessions, accounts, ownership, schema, infrastructure or Git publication.

## Exact implementation inventory

**Eight new files:**

1. [transactions.server.ts](../../apps/web/src/lib/auth/transactions.server.ts):
   secure values, S256 derivation, nonce equality helper and injected manager.
2. [transaction-store.server.ts](../../apps/web/src/lib/auth/transaction-store.server.ts):
   trusted profile, fixed bounds, atomic memory store, tombstones and lifecycle.
3. [transaction-cookies.server.ts](../../apps/web/src/lib/auth/transaction-cookies.server.ts):
   dedicated opaque cookie metadata only.
4. [transactions.test.ts](../../apps/web/tests/server/transactions.test.ts): 51 tests.
5. [transaction-store.test.ts](../../apps/web/tests/server/transaction-store.test.ts): 33 tests.
6. [transaction-cookies.test.ts](../../apps/web/tests/server/transaction-cookies.test.ts): 7 tests.
7. [OIDC_TRANSACTION_SECURITY.md](../development/OIDC_TRANSACTION_SECURITY.md).
8. This baseline.

**One modified file:** [inert.test.ts](../../apps/web/tests/server/inert.test.ts):
extends the existing guarded imports from three modules to six and asserts new
exports. No import guards, network denial or production server-only marker removed.

No accepted session/config/cookie module, frontend page, backend, dependency
manifest/lockfile, migration, approved specification or historical report changed.

## Implemented security contracts

- Separate 32-byte Node cryptographic draws for state, nonce, PKCE verifier and
  browser binding; canonical unpadded base64url; standard SHA-256 S256 derivation.
- Frozen trusted context: exact origin/issuer/client/redirect/transport profile.
  No session-key access or environment/default/provider fallback.
- SHA-256 state lookup and browser-binding digests; bounded inputs before store
  operations; timing-safe fixed-size secret-derived comparisons where applicable.
- Store-owned injected monotonic integer-millisecond clock, fixed 300,000ms
  deadline, rejection at equality, zero allowance, backward/invalid clock rejection.
- Synchronous compare/check/terminal write: no await or external callback between
  correlation and consumption. Private context returned once per shared instance.
- Terminal consumed/cancelled records drop private-field references and retain
  bounded tombstones until original expiry. Explicit sweep and irreversible close.
- Capacity 128 includes all retained states. No live eviction; at most three
  collision attempts. Restart creates an empty store and cannot recover a flow.
- Cookie attributes only: HTTPS __Host-tc_oidc_transaction or explicit local
  tc_oidc_transaction_local; HttpOnly/Lax/Path=/, no Domain, correct Secure/deletion.
- No automatic cookie clearing or transaction restoration after downstream failure.
- Nonce equality is not ID-token verification. Transactions cannot mint identity
  sessions, access tokens, internal accounts or resource permissions.

## Verification environment and evidence

Used preserved Node **26.14.0**, npm **11.21.3**, Python **3.11.9** and installed
dependencies. No install, upgrade, registry request or lock change. JS tests and
builds ran in a fresh source/dependency copy at
`C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TMz0ev/t2/w`.
No environment/credential files copied. Runtime PATH/telemetry/offline npm settings
were process-scoped. Python used a fresh external basetemp, no cache/bytecode writes.

Ignored new evidence: `tmp/milestone-3d2b/verify.py`, preflight and dependency-copy
records, exact command/cwd/exit JSON, logs, JUnit, mutation summaries, import checks
and final source/preservation records. Earlier evidence was not overwritten.

### Failures and recovery

The first focused Node launch exited 1 **before collection**: an older external
temporary verification copy no longer contained the Vitest entry file. Its initial
copy covered 16,819 files but was not a complete dependency prerequisite. No test
pass or application defect was inferred. The runner then copied missing files
from the preserved repository-local 3D.2a dependency workspace: **19,103** source
files hash-checked, **2,284** missing files copied. Existing destination bytes had
to match; no dependency installation/version substitution or source repair.
That failed-launch evidence remains. The recovered focused run passed 85 tests.
Six further explicit receipt-shape/binding regressions were added before final
verification; final focused count is 91. Production transaction code did not need
a failure-driven correction, and no assertion was relaxed to make a test pass.

### Actual final results

| Check | Observed result |
| --- | --- |
| Focused new transaction suites | **91 passed**, 3 files, exit 0 |
| Complete Node server suite after final additions/mutations | **253 passed**, 5 files, no failures/skips, exit 0 |
| Existing component suite | **16 passed**, no failures/skips, exit 0 |
| Python offline unit/contract regressions | **353 passed**, one pre-existing Starlette/HTTPX deprecation warning, exit 0 |
| Strict TypeScript | next typegen + tsc --noEmit, exit 0 |
| ESLint | eslint . --max-warnings 0, exit 0, no warnings |
| Positive new server-module import build | exit 0 |
| Client import of the new server modules | expected exit 1 with actual server-only/Client Component errors |
| Final normal production build, probe removed | exit 0; original seven application routes |
| Build private-canary scan | 112 browser/prerender text assets, zero hits; limited leak coverage |

No application server or provider was started. The temporary import-probe page
existed only in the disposable copy; removed before the final normal build. Its
expected client-build failure is not a failure of the normal application build.
The guarded fresh import test covers all six auth modules without bypassing the
real marker, crypto code or the existing import-safety protections.

## Controlled mutation evidence and L2 lesson

Every mutation was applied only to the disposable copy, with real crypto and
the relevant valid-control fixtures. Root source bytes stayed unchanged and
disposable sources were restored before the final complete suite/build.

| Removed/changed effective condition | Expected failing assertions observed |
| --- | --- |
| Terminal consume write (state and private-context removal) | 3: sequential replay, competing consumers and downstream-failure reuse |
| Shared expiry predicate used by consumption/sweeping | 2: equality and post-deadline |
| Consumption expiry check only | 2: equality and post-deadline |
| Sweeping expiry check only | 1: lazy-expiration lifecycle |
| S256 derivation replaced with plain verifier | 1: published known-answer vector |
| Browser-binding comparison | 1: valid state with only wrong binding |
| Origin comparison | 1: only origin differs |
| Issuer comparison | 1: only issuer differs |
| Client comparison | 1: only client differs |
| Redirect comparison | 1: only redirect differs |
| Transport-profile comparison | 1: only profile differs |
| Nonce equality comparison | 1: same-format, otherwise valid wrong nonce |

All **12** variants above exited 1 for their expected **16 total assertion
failures**, not module-load, configuration or unrelated cryptographic failures.
They were repeated against the final test source after the six additional cases.
The expected failures are retained, not reported as passing production tests.

Redundant replay checks were also examined separately: removing only the status
check **passed** the focused replay test because missing private context still
rejects; removing only the private-context check **passed** because terminal
status still rejects. Removing both checks produced **1 intended assertion
failure**, exit 1. These two surviving controls demonstrate the remaining guard,
not independent coverage of a removed guard. Together: **15 final controlled
variants**, 13 detected failures and 2 expected protective controls.

Important negative tests establish a successful control, change the selected
property, assert the rejection reason and lifecycle, and confirm other valid
transactions remain usable. Direct-store context tests compare bounded scalars
against the stored validated profile, avoiding origin/redirect configuration
coherence checks masking the specific correlation comparison. No removal
experiment modified actual production working-tree source or accepted L1/L2 history.

## Exact command forms

Pinned executables: `tmp/milestone-3c/node-v26.14.0-win-x64/node.exe` and its
`node_modules/npm/bin/npm-cli.js`. All absolute commands and cwd/exit details
are retained in the new JSON records; these are the equivalent forms:

```powershell
# From isolated copy apps/web, with pinned node on child PATH:
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts tests/server/transactions.test.ts tests/server/transaction-store.test.ts tests/server/transaction-cookies.test.ts --reporter=default --reporter=junit --outputFile=$out/focused-final.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --reporter=default --reporter=junit --outputFile=$out/server-reviewed.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.config.ts --reporter=default --reporter=junit --outputFile=$out/component-final.xml
# From isolated copy root:
& $node $npmCli run typecheck
& $node $npmCli run lint
& $node $npmCli run build
# From repository, existing isolated Python; process env disables bytecode/cache:
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TMz0ev/t2/python-tests --junitxml tmp/milestone-3d2b/python-regressions.xml
```

The ignored runner's mutations-final and replay-controls modes record each exact
changed expression, test selection, expected failures and restored-copy result.
No new dependency resolution or installation command was executed.

## Preservation and remaining limits

Starting preservation compared **19,932** files across eight protected Python/Node
environments/runtimes and hashed **277** selected earlier repository-local evidence
files. Final records compare those same bytes, all original tracked sources,
index/branch/HEAD, the new inventory and the actual tested-code copy. No earlier
snapshot is overwritten to accommodate changes. Static foundation/Git results
and final preservation are reported in the continuation below.

No database/Docker/identity-provider/cloud resource was read or modified. Database
data preservation is an operational exclusion here, not a fresh live SQL check.
Original migration 20261201_0001, synthetic routes/contracts, FastAPI RS256
verification, JWE/cookie modules, frontend routes, manifests/locks, historical
checkpoint reports and all 17 OPEN identifiers remain protected.

Only consumers of the **same store instance/event loop** have one-time guarantees.
No cross-process persistence, distributed replay prevention, automatic shared
Next.js singleton, worker/hot-reload continuity or production topology is claimed.
The fixed cookie expresses one current browser flow; copied old bindings and
multiple-tab/racing-response behavior are explicitly limited in the contract.
No HTTP cookie delivery, ID-token nonce integration, real entropy audit, provider
interoperability, token retention, account/ownership policy or production readiness.

The approved offline completion criteria are met by the executed primitive tests
and preservation checks, subject to independent review. 3D.2c requires new owner
authorization for protocol library/version, route contracts, provider metadata,
client authentication, bounded exchange/response processing and ID-token checks.
Never silently add access tokens to accepted identity-only sessions. Stop here;
no staging, commit, push, PR, merge or later checkpoint is authorized.

## Final static verification

Executed the read-only repository foundation validator: **exit 0**, checking
**143** blueprint directories, **9** required documents, **717** local Markdown
links, **25** ignore protections and **235** Git-visible files with six limited
credential-pattern groups. No credential candidate reported; not a comprehensive
secret audit. Both `git --no-optional-locks diff --check` and
`git --no-optional-locks diff --cached --check` returned **exit 0**. Separate final
whitespace inspection covers all eight untracked files and the modified test.

Final source/preservation records are new task-local artifacts, not replacements
for prior evidence. They verify **226** unchanged original source files, exactly
the one modified/eight added paths above, all **19,932** protected environment
files and the same **277** earlier evidence files. Branch/HEAD/index stay at the
preflight values, with no staged files, conflicts or deleted sources. Tested
code bytes are compared with the actual repository, not a mutated copy. No live
database/resource preservation claim is substituted for these source checks.

## Independent audit qualification closure - 2026-12-16

Authority: owner's explicit bounded qualification-closure task. The independent
audit's historical verdict was **Accept with qualifications**: 3D2b-A1 and
3D2b-A2 were Low, with no Critical/High/Medium defect or demonstrated current
authentication bypass. This appended continuation preserves that verdict,
original implementation results, mutation evidence and the prior L1/L2 history.
**Both findings meet technical closure criteria; owner review/acceptance remains
pending.** No Git staging or publication is authorized by this status.

### Closure preflight and exact delta

Revalidated origin, branch `feat/milestone-3d2b-oidc-transactions`, HEAD
`826ce9a53d0ae21e5d905fe23d9794cdfb43c898`, all **235** source hashes against the
implementation and independent-audit snapshots, unchanged index, no staging or
conflicts. The expected **8 new + 1 modified** checkpoint inventory matched.
The closure adds no Git-visible path; it changes only four existing checkpoint
files: transaction-store.server.ts, transaction-store.test.ts,
transactions.test.ts and this append-only record. The development contract already
requires permanent shutdown and exact nonce binding; no contract edit is needed.

Preflight preserved **140** implementation evidence files, **277** earlier
repository-local evidence files, **51** independent-audit record files, and
**19,932** files across eight protected Python/Node environments/runtimes.
New evidence is separate under ignored `tmp/milestone-3d2b-closure`; original
implementation and audit records are not overwritten or altered.

### 3D2b-A1 - reentrant shutdown

- **Original finding/impact (Low):** an injected clock could call close and then
  return a valid timestamp during begin. Allocation still completed, leaving one
  pending private record in a store reporting closed. Later consumption rejected
  the closed store; this was a trusted-callback lifecycle defect, not an observed
  external authentication bypass.
- **Root cause:** the shared clock reader checked closed only before invoking the
  injected callback. The clock could clear/close the store before allocation
  resumed. There was no second closed-state check after that callback returned.
- **Small correction:** the [shared clock reader](../../apps/web/src/lib/auth/transaction-store.server.ts)
  rechecks closed immediately after clock returns, before clock validation or
  any subsequent record operation. One guard and its explanatory comment were
  added. TTL, capacity, consume transition, cleanup and replay policy are unchanged.
- **Regression:** [store tests](../../apps/web/tests/server/transaction-store.test.ts)
  exercise begin, consume, cancel and sweep closing reentrantly from the clock.
  Each first creates/consumes a valid control, then checks exact closed rejection,
  no returned result/private context, zero retained/pending records, absence of
  the pending state, and continued rejection after shutdown.
- **Before the fix:** the focused run produced **4 failures and 1 passing A2
  control** (253 filtered out), exit 1. Begin and sweep incorrectly succeeded;
  consume/cancel instead returned invalid_transaction after the clock cleared the
  map. These directly related paths share the same corrected clock reader.
- **After the fix:** all four A1 cases pass, including ordinary creation and
  consumption controls. The full replay/concurrency/expiry/capacity tests pass.
- **Closure:** corrected and offline-verified, pending owner acceptance.

### 3D2b-A2 - issued-to-consumed nonce association

- **Original weakness (Low):** the positive helper assertion compared the consumed
  nonce with itself, and the general generation test did not compare that value
  with begin's issued nonce. Equality with itself could not prove persistence of
  the independently issued value. The actual production assignment was correct.
- **Independent evidence:** changing only stored nonce from raw.nonce to the
  same-format raw.codeVerifier still passed all **91** original transaction
  tests. An independent probe then rejected the correctly issued nonce against
  the corrupted consumed context. This was missing regression coverage, not a
  demonstrated bug in the unmodified production nonce assignment.
- **Test correction:** [transaction tests](../../apps/web/tests/server/transactions.test.ts)
  explicitly assert `consumed.nonce === flow.nonce` and verify the helper with
  those separately obtained values. A new named A2 round-trip test checks two
  flows; generation and the existing wrong/missing/type nonce cases now also
  verify issued-to-consumed equality. The negative cases, exact rejection reasons,
  terminal lifecycle and unrelated controls remain. Boolean equality assertions
  avoid printing synthetic nonce values on expected mutation failure.
- **Disposable mutation:** repeated the auditor's single-field substitution with
  all other fields, clocks and cryptography unchanged. The corrected generation
  case, named A2 case and three nonce cases produced **5 intended AssertionError
  failures**, exit 1, at the association assertions (false versus true). There
  were no configuration, import, type or unrelated fixture failures.
- **Restoration/positive result:** production working-tree bytes were never
  weakened; disposable source was restored byte-for-byte. The normal focused
  run passes all five A1/A2 cases, and the complete transaction suite passes.
- **Closure:** corrected coverage detects the association regression, pending
  owner acceptance. No production nonce logic, helper or authorization policy
  was changed to satisfy a test.

### Executed closure verification

Used existing **Node 26.14.0 / npm 11.21.3 / Python 3.11.9**, preserved dependencies
and a new isolated copy at
`C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TMz0ev/cb/w`.
Copied/hash-checked **19,177** existing dependency files; no reinstall, upgrade,
registry request or protected-environment write. The Python basetemp was outside
the checkout and cache/bytecode writes were disabled.

| Check | Actual closure result |
| --- | --- |
| Focused A1/A2 after correction | **5 passed**, 253 intentionally filtered out, exit 0 |
| Complete transaction suites | **96 passed** (52 transaction + 37 store + 7 cookie), no failures/skips, exit 0 |
| Complete server suite | **258 passed**, no failures/skips, exit 0 |
| Existing component regressions | **16 passed**, exit 0 |
| Python offline regressions | **353 passed**, exit 0; same pre-existing Starlette/HTTPX warning |
| Strict TypeScript | next typegen + tsc --noEmit, exit 0 |
| ESLint | eslint . --max-warnings 0, exit 0, no warnings |
| Server import build | exit 0, isolated probe only |
| Client import build | expected exit 1, actual server-only/Client Component rejection |
| Normal production build after probe removal | exit 0, original route set |
| Nonce-association corruption | expected exit 1, five intended association assertion failures |

Exact command forms, with pinned executables and isolated cwd (full absolute
command/cwd/exit records and JUnit/logs are retained in the new evidence directory):

```powershell
# From cb/w/apps/web:
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --testNamePattern '3D2b-A1|3D2b-A2' --reporter=default --reporter=junit --outputFile=$out/focused-after-fix.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts tests/server/transactions.test.ts tests/server/transaction-store.test.ts tests/server/transaction-cookies.test.ts --reporter=default --reporter=junit --outputFile=$out/transactions-final.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --reporter=default --reporter=junit --outputFile=$out/server-final.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.config.ts --reporter=default --reporter=junit --outputFile=$out/component-final.xml
# From cb/w:
& $node $npmCli run typecheck
& $node $npmCli run lint
& $node $npmCli run build
# From repository; existing isolated Python, no cache/bytecode writes:
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TMz0ev/cb/python-tests --junitxml tmp/milestone-3d2b-closure/python-regressions.xml
```

The expected pre-fix and mutant failures are retained, not counted as successful
production tests. The two source-copy probes created no repository route; the
temporary probe page was removed before the normal production build. Existing
module-import guards and real encryption tests remain enabled.

### Preservation and remaining limitations

The closure's final preservation records compare all 235 source paths, require
only the four authorized content changes, verify this report's original bytes
as an unchanged prefix, and check earlier evidence/environments/index/HEAD.
The original 8-new/1-modified Git inventory must remain unchanged, without staging
or conflicts. Source hashes and final static results are retained separately,
not substituted into the original implementation/audit snapshots.

The accepted FastAPI/JWE/cookie implementations, migration/schema, frontend
routes, dependency manifests/locks, historical reports and all 17 OPEN entries
remain protected. No provider, database, Docker, infrastructure or cloud operation.
No new authentication route, ID-token validation, token retention, account,
ownership, shared store or 3D.2c work. Existing same-instance guarantees, copied
binding limitations, browser/provider verification gaps and production exclusions
are unchanged. Both findings remain individually traceable for an eventual
owner-authorized Git commit; no staging, commit, push, PR or merge performed.

### Closure static verification

Ran `powershell -NoProfile -ExecutionPolicy Bypass -File automation/validation/Test-RepositoryFoundation.ps1`:
**exit 0**, checking **143** directories, **9** required documents, **720** local
Markdown links, **25** ignore protections and **235** Git-visible files using
six limited credential-pattern groups. No credential candidate reported; limited
static coverage only. Both Git diff/cached-diff whitespace checks returned exit 0.
The final preservation record separately retains the exact source hashes,
four-file delta, append-only check, unchanged index and evidence/environment
comparisons. The starting snapshots and all original audit records remain separate.
