# Milestone 3E — backend account foundation

Recorded **2026-12-21**. Status: **implemented and locally verified; awaiting
independent review and separate Git authorization**. This is the first account-only
slice, not completion of ownership, browser integration or Milestone 3.

## Authority, reconciliation and starting state

The owner confirmed documentation PR merge and authorized fast-forward
synchronization, a new implementation branch, backend accounts/migration/API,
permission/grant/readiness controls and isolated testing. No staging, commit,
push or PR is authorized for this implementation.

- Previous local main: `21a348ff314f5aca5d0cfce5092fd7ffb5601198`.
- Recovered interrupted operation: fetch had completed; no main switch or new
  implementation branch had occurred. The fetch was not repeated.
- Documentation PR **#9** merge: `db62f333a393c3832c1161cf5cf3ce21e08da6e5`,
  parents previous main and documentation commit
  `1dd27cfca50b7dea50f183e4d9cb478e43c451ad`. Its tree matched that reviewed commit.
- `git switch main`, `git merge --ff-only origin/main`, then
  `git switch -c feat/milestone-3e-account-foundation` succeeded. The branch started
  clean with no staged/untracked paths or conflicts; main equals origin/main.
- Accepted [3E contracts](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md),
  ADRs and [continuity](../development/CODEX_PROJECT_CONTINUITY.md) govern scope.
  The next ownership revision remains future work; no settled design was reopened.

## Environment readiness and safe recovery

Initial Docker Linux-pipe access failed both inside and outside the sandbox.
The supported `docker desktop start --detach --timeout 45` request reported
already running; subsequent status/engine inspection confirmed Linux availability.
No installation or Docker recreation was performed. The original stopped
PostgreSQL container was inspected before `docker start` of its exact ID.

- Container ID `a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b`.
- Image `postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`.
- Named volume `travel-concierge-ai-local-pg18-data`, original creation/labels;
  loopback-only port 5432, original mount. No volume/container deletion/recreation.
- PostgreSQL system identifier `7714354641624707115`; roles and previous database
  identities were verified read-only before new allocations. Development OID
  16387 stayed unmigrated; the two original 2D rows were not changed.
- Python 3.11.9, uv 0.13.8, Git 2.55.0.windows.5, Windows PowerShell 5.1.
  uv was absent from PATH but available at the recorded local executable.
- Existing accepted 38-package graph was available. New editable/wheel/mutation
  environments were created under ignored checkpoint scratch using locked,
  offline cache installs. No protected environment was reinstalled or replaced.

## Implemented contract

See [ACCOUNT_FOUNDATION.md](../development/ACCOUNT_FOUNDATION.md) for exact
interfaces, SQL transaction model, errors, grants and operational commands.

`POST /api/v1/accounts` requires `account:bootstrap` and exact `{}`, returning
201 new / 200 existing active, `{id}`, and `Location: /api/v1/me` after commit.
`GET /api/v1/me` requires `account:read`; missing account is 403 `account_required`.
Disabled accounts deny with existing 403 `permission_denied`, without reactivation.
Both reuse the real accepted RS256 boundary, reject extra identity inputs and
return sanitized request-ID envelopes. Authentication/scope checks perform no SQL.

Revision **20261221_0002**, child of unchanged **20261201_0001**, creates only
accounts: UUID, issuer(512)/subject(255), exact C-collated unique identity, named
checks, timestamptz CURRENT_TIMESTAMP and active=true. Runtime SELECT plus INSERT
on id/issuer/subject only; no active/created_at assignment, UPDATE/DELETE/TRUNCATE
or schema administration. Readiness requires exact current schema/head/access,
including denial of excess column-level UPDATE. No startup/readiness migrations.

The conflict path uses DO NOTHING and a subsequent READ COMMITTED read, not an
aborted-session retry. Route-owned transactions include lookup and commit before
success; cleanup rolls back remaining work and closes. New-purpose allocation
guards verify cluster/OID/owner/marker on the DDL connection and reject old-purpose
targets for the account head. Account downgrades fail before DDL.

## Executed verification

| Check | Actual result |
| --- | --- |
| Initial focused account unit/HTTP suite | 44 passed, one existing Starlette/httpx warning; real RS256 verification, no live services |
| First complete offline run | 396 passed, one failed stale exact-path assertion; diagnosis retained separately |
| Corrective complete offline run, fresh editable environment outside checkout | 397 passed, one existing warning, 18.55s, exit 0; later source-docstring confirmation also passed 397 |
| Final complete offline run after eight isolation guard cases | **405 passed**, one existing warning, 13.81s, exit 0; 353 previous regressions plus 52 account/isolation cases |
| First fresh PostgreSQL suite | **25 passed**, 3.34s, exit 0, three new allocations, zero final connections |
| Second fresh PostgreSQL suite after excess-grant readiness coverage | 27 passed, 4.14s, exit 0, three different new allocations, zero final connections |
| Final fresh PostgreSQL suite with explicit API-target guard | **27 passed**, 4.00s, exit 0, three further new allocations, zero final connections |
| Final pre-connect migration target checks | Eight otherwise-valid offline API/migration target negatives; final harness also checked actual three current targets and returned 200 readiness/liveness after no-op head verification |
| Disposable-copy mutation controls | Unmodified copy 44/44 passed; four security-policy variants each caused intended test failures, copy restored |
| Editable and installed-wheel gates outside checkout | Both passed: 36 inert modules, five migration assets, one head, startup/liveness/cleanup and unavailable-DB readiness smoke |
| Wheel source comparison | 45 wheel entries, 41 source payloads matched current bytes; new modules/revision included |
| Installed-wheel live Alembic drift check | Exit 0: No new upgrade operations detected, on final run's purpose-bound constraints allocation only |
| Lock/dependency consistency | `uv lock --check --offline` and `uv pip check` passed; 38 distributions; no manifest/lock version changes |
| Existing OpenAPI preservation | Four old paths and seven existing schemas identical to the merged factory's offline export; only accounts/me added |

Final offline command used the new editable environment, an outside-checkout cwd,
absolute unit/contract paths and external basetemp:

```powershell
& .\tmp\milestone-3e-accounts\editable-check\Scripts\python.exe -I -B -m pytest C:/Users/VaVa/Desktop/travel-concierge-ai/tests/unit C:/Users/VaVa/Desktop/travel-concierge-ai/tests/contract -q --tb=short --show-capture=no -p no:cacheprovider --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-dn09Me/3e-offline-005
& .\tmp\milestone-3e-accounts\editable-check\Scripts\python.exe -B automation/validation/run_account_tests.py --directory tmp/milestone-3e-accounts/run-03 --evidence-directory docs/engineering-log/evidence/milestone-3e-account-foundation-20261221/run-03
```

The retained [primary evidence](evidence/milestone-3e-account-foundation-20261221/)
contains exact command arrays, test-case outcomes, allocation identities,
independent persistence/rollback/race proofs and source/manifest checks.
No live Keycloak/browser or historical 2E integration rerun is claimed.

### Failure diagnosis and correction

The first offline failure was `test_verifier_construction_and_production_routes_remain_unconfigured_by_default`
in the existing identity tests, line 494: its old OpenAPI set excluded accounts/me.
Only those authorized paths were added to the assertion; verifier-default and
security-scheme assertions were retained. No JWT production code or verification
policy changed. The original failure summary remains in `offline-first-run.json`.

Final harness review made both API and migration URL bindings explicit before
any test connection (not only before DDL). Five API-target and three migration-
target negative cases demonstrate wrong database/role/host/port rejection against
otherwise-valid controls, without making network connections. The nine allocated
databases were always generated for this checkpoint; no actual wrong-target write
occurred. A third fresh suite covers the API guard; the final pre-connect smoke
checks the added migration guard on three current allocations without new data.

One installed-wheel drift invocation initially used a relative interpreter path
from an outside-checkout cwd and failed before Python/SQL execution. Correcting
the command to the absolute interpreter path passed. No source change was needed.
The build's disabled-byte-compilation warning follows the no-bytecode setting.
The pre-existing Starlette/httpx deprecation was not 'fixed' by a dependency upgrade.

### Mutation evidence and test quality

All experiments used a separately installed disposable source copy and retained
unchanged test assertions. The production working tree was never mutated.

| Removed protection | Intended detection |
| --- | --- |
| Bootstrap disabled-account denial | Domain expected exception and real HTTP disabled-account result both fail (2 failures) |
| Read disabled-account denial | Domain expected exception and HTTP disabled-account result both fail (2 failures) |
| SQL subject-equality predicate | Repository SQL assertion fails on conflict/read path (1 failure) |
| Bootstrap exact-scope dependency | Otherwise-valid real RS256 requests with missing/similar scope wrongly succeed, causing 2 intended failures |

Valid controls, specific status/error assertions and lifecycle postconditions are
used; these are application-policy regressions, not cryptanalytic work or proof
of real-provider interoperability. Exact cases and mutated-source hashes are in
`mutations.json`. No ownership-query mutation is claimed before ownership exists.
The 44-case mutation run predates the eight additional pre-connect isolation
cases; it does not claim those later tests participated in the mutation runs.

## New allocations retained for review

All are owned by `tc_migration`, purpose `milestone-3e-accounts`, on the original
verified cluster. Full names, allocation IDs, markers and paths are retained in
each run's `allocations.json`; private environment files are never copied here.

| Run | Application OID | Legacy-upgrade OID | Constraints OID | Passed |
| --- | --- | --- | --- | --- |
| First | 32778 | 32779 | 32780 | 25 |
| Second | 32886 | 32887 | 32888 | 27 |
| Final | 32994 | 32995 | 32996 | 27 |

Each run upgrades empty application/constraint targets. Its distinct legacy target
is first upgraded to the exact original revision, seeded with one synthetic row,
then upgraded forward; all persisted trip fields match before/after, with no
ownership table/backfill. All end at 20261221_0002. Re-upgrade is a no-op and drift
checks pass. A guarded downgrade attempt is rejected without DDL or data change.
Real commit/race/disabled/rollback-success account rows and one legacy draft per
legacy target are intentionally retained; ordinary savepoint tests leave no rows.
All three runs ended with zero connections. No database is automatically deleted.

## Original E1–E7 progress and remaining boundaries

| Criterion | Current account-only evidence / future work |
| --- | --- |
| E1 | One packaged forward head and outside-checkout assets verified |
| E2 | Exact unique binding, four concurrent independent requests, one creator; disabled/no-reactivation tested |
| E3 | Account rollback/commit proof verified; draft/ownership atomicity remains unimplemented |
| E4 | Account direct API authorization verified; owned trip create/list/get remains unimplemented; old trip routes unchanged |
| E5 | Old allocations preserved; fresh legacy row survives account upgrade exactly, without association |
| E6 | Account-specific head/schema/grants/readiness verified; ownership schema/readiness deferred |
| E7 | Nine new recorded OID/owner/marker/cluster-bound allocations; original targets unchanged |

All 17 OPEN rows remain untouched. Production identity, browser API token custody,
real provider configuration/JWKS rotation and browser acceptance remain unresolved
or separately gated. No copied-cookie revocation policy is changed. The old
78-record historical audit loss remains qualified, not reconstructed.

## Preservation and handoff limits

The [preservation plan](evidence/milestone-3e-account-foundation-20261221/PRESERVATION_PLAN.md)
identifies the stable repository primary collection before tests; scratch contains
no sole retained essential outcome. New manifests identify preservation-time
bytes, not earlier historical execution. Independent off-device backup of this
new collection remains **pending separate authorization**; no full preservation
or production-readiness claim follows. No provider/cloud/identity-provider account setup occurred.

Seven protected Python environments matched all **17,993 recorded file hashes**;
the original repository-local offline 3D.2c/closure directories matched **20,345
recorded identities**, with no changed/missing entries. This does not recover any
of the separately lost external audit records. All 16 original database snapshots
matched their OID/owner/marker/table/revision/row hashes after isolated verification.

The final source wheel is in ignored `dist-final`; `packaging-final.json` identifies
its hash and matches all 41 source payloads. Earlier packaging records identify
authentic intermediate artifacts, retained rather than overwritten. No frontend
build/browser suite was rerun because frontend source and dependencies are unchanged.

The accepted FastAPI verifier, BFF/session/transaction code, trip routes/models,
initial revision, dependency manifests/locks, historical baseline reports and
recovered sources are protected. The current changes and source hashes are listed
in the final preservation report/manifest. All implementation changes must remain
unstaged; owner review and separate Git authorization are still required.

## Complete source/document change inventory

The 28 non-evidence changes are listed below. The additional new sanitized evidence
payloads and administration files are enumerated individually in the collection's
MANIFEST.json and CHECKSUMS.sha256; no ignored private environments, allocations,
wheels or scratch copies belong to the proposed source set.

| Status | Repository-relative path |
| --- | --- |
| Modified | `README.md` |
| Modified | `automation/scripts/allocate_test_database.py` |
| Modified | `automation/scripts/local_postgres.py` |
| Modified | `automation/validation/verify_python_package.py` |
| Modified | `database/migration.py` |
| Modified | `database/models/__init__.py` |
| Modified | `database/readiness.py` |
| Modified | `docs/development/CODEX_PROJECT_CONTINUITY.md` |
| Modified | `services/api/app/main.py` |
| Modified | `services/api/app/middleware/errors.py` |
| Modified | `tests/conftest.py` |
| Modified | `tests/contract/test_api.py` |
| Modified | `tests/integration/conftest.py` |
| Modified | `tests/unit/test_database_contracts.py` |
| Modified | `tests/unit/test_identity.py` |
| Modified | `tests/unit/test_openapi_export.py` |
| Added | `automation/validation/run_account_tests.py` |
| Added | `database/migrations/versions/20261221_0002_accounts.py` |
| Added | `database/models/accounts.py` |
| Added | `database/repositories/accounts.py` |
| Added | `docs/development/ACCOUNT_FOUNDATION.md` |
| Added | `docs/engineering-log/MILESTONE_3E_ACCOUNT_FOUNDATION_BASELINE.md` |
| Added | `packages/domain/accounts.py` |
| Added | `packages/shared/schemas/accounts.py` |
| Added | `services/api/app/api/v1/accounts.py` |
| Added | `tests/contract/test_accounts.py` |
| Added | `tests/integration/test_account_foundation.py` |
| Added | `tests/unit/test_accounts.py` |

## Final static verification and review gate

`Test-RepositoryFoundation.ps1`, `git diff --check` and `git diff --cached --check`
passed with exit 0. Foundation checks covered 143 directories, nine required
documents, 859 local links and 25 ignore protections, plus a limited six-pattern
credential scan. New files were separately checked for whitespace and credential
patterns; a clean scan is not a comprehensive security audit. Final manifest and
checksum readback verifies the retained collection; independent backup is pending.

The complete proposed inventory is 71 changed paths: 16 modifications,
55 additions and zero deletions. This includes 28 source/document paths above
and 43 new evidence/administration files listed in the manifest. Of the 259
starting Git-visible files, 243 remain byte-identical; only the 16 approved
implementation/current-document files changed. All changes remain unstaged.
Local main/origin tracking main and implementation HEAD remain the PR #9 merge.

The full 27-case final live run preceded the last migration pre-connect guard;
that added guard is separately covered by the final 405-test offline suite and
the three-target real pre-connect/readiness smoke. No application/ORM/schema
behavior changed between those checks. Final source packaging matches current
bytes. No claim of an independent source audit, real provider/browser acceptance,
production readiness or full 3E completion is made. The checkpoint is ready for
independent review; Git publication and an off-device evidence backup need their
own authorization. Do not automatically start ownership or later milestones.

The new evidence collection has a leaf-scoped `.gitattributes` with text conversion
disabled: retained Windows output bytes and their hashes must survive future Git
staging/checkouts unchanged. Git clean-filter hashes are checked against raw bytes
without staging. No original record is normalized or rewritten to achieve this.

## Qualification closure — 2026-12-22

Authority: the owner's "ok proceed" following the second-pass source-review
recommendations R1/R2. This bounded continuation changes readiness, tests and
documentation only. It is not a new independent audit, approval of staging,
ownership implementation or provider activation. Earlier baseline text and sealed
evidence remain intact; new records are in the separate
[qualification collection](evidence/milestone-3e-account-qualification-20261222/).

### Starting identities and scope

Branch `feat/milestone-3e-account-foundation`, HEAD
`db62f333a393c3832c1161cf5cf3ce21e08da6e5`; 71 unstaged paths (16 modified,
55 new), no conflicts. All 271 non-evidence source hashes matched the final
implementation snapshot, as did 41 manifest entries, 42 checksum entries and
both sealed collection anchors. No work was reset, restaged or recreated.

Only six existing source/document paths changed in this continuation:

- `database/readiness.py`
- `tests/unit/test_accounts.py`
- `tests/integration/test_account_foundation.py`
- `docs/development/ACCOUNT_FOUNDATION.md`
- `docs/development/CODEX_PROJECT_CONTINUITY.md`
- This engineering baseline (append only).

Additional new records are explicitly inventoried in the qualification manifest;
ignored tooling, private environments and disposable module copies are excluded.

### R1 — account-schema drift detection (Low)

Original finding: account readiness checked columns, primary/unique/check
constraints and collation, but not unexpected foreign keys or standalone indexes.
Privileged DDL drift could leave readiness green while interfering with bootstrap.
This was not evidence of current database drift or an authentication bypass.

Correction: reject account foreign keys and require the exact reflected backing
index of `uq_accounts_issuer_subject`. PostgreSQL omits the primary-key index
from this reflection and labels the unique-constraint duplicate; that approved
duplicate is accepted, not mistaken for unapproved standalone DDL. No migration,
model, runtime grants or data was changed to implement this check.

Eight otherwise-valid offline reflection cases first failed against the original
checker at the intended `assert ... is False`, then passed after correction.
Cases cover foreign keys, standalone unique/nonunique indexes, missing backing
index, wrong index columns/name, nonunique backing and absent duplicate binding.
Each starts from a successful valid-catalog control.

Fresh real PostgreSQL tests independently add one foreign key, one standalone
unique index and one nonunique index to the NEW constraints allocation. Each
observes readiness 200 before, 503 after the intended drift, liveness 200,
then readiness 200 after exact restoration, unchanged revision and zero account
rows. No retained older target is modified. Disposable policy mutations remove
the FK guard (1 intended failure), index policy (7), then both (8). The copied
unmodified checker passes all eight controls; no syntax/import/setup failures
are counted as mutation detection. **R1 meets technical closure criteria.**

### R2 — exact identity-read association coverage (Low)

Original finding: the case/issuer integration test proved distinct creation only;
the repository conflict-path test checked SQL predicate names but not bound
values. Actual lookup code was exact. This was a regression-coverage gap, not
a demonstrated current cross-account read or bypass.

Correction: three repository read cases now assert exact issuer/subject bound
parameters, and the existing conflict-path assertion also checks those values.
The two real identity-variation cases now bootstrap distinct committed accounts,
GET each verified identity's own ID, recreate the first application and GET its
original ID again, then independently confirm both database bindings. The
different-issuer case uses separately trusted verifier configurations; it does
not make one verifier trust arbitrary request-supplied issuers.

Disposable repository copies lowercase subjects (2 intended assertion failures)
or remove the `-other` issuer suffix (1). Failures show the specific wrong SQL
bound value; unchanged assertions are not relaxed. Actual repository, verifier
and HTTP policies remain unchanged. **R2 meets technical closure criteria.**

### Executed checks and retained diagnostics

| Check | Actual result |
| --- | --- |
| Pre-correction R1 regression | 8 intended failures, no setup failures; output preserved |
| Focused account unit/HTTP tests after correction | 63 passed, exit 0 |
| Full offline suite, first command | 415 passed / 1 failed: existing import test correctly rejected a checkout-local basetemp |
| Corrected full offline command, external cwd/basetemp | **416 passed**, 17.83s, exit 0; one unchanged Starlette/httpx deprecation |
| Fresh real PostgreSQL suite | **30 passed**, 7.26s, exit 0; three new allocations, zero final connections |
| Policy mutation control and five variants | Control 8 passed; all five targeted variants detected with intended assertions |
| New wheel build / editable and installed-wheel checks | Passed outside checkout; 36 inert imports, five migration assets, one head, startup/cleanup smoke |
| New wheel byte check | Updated readiness payload matches current source exactly |
| Lock consistency / installed dependency health | Passed offline; 38 distributions, no dependency-version changes |

Exact command arrays, cwd, exit codes and output hashes are retained in separate
JSON/text pairs. Core final commands (run from the repository unless noted):

```powershell
& C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-3e-accounts/editable-check/Scripts/python.exe -I -B -m pytest C:/Users/VaVa/Desktop/travel-concierge-ai/tests/unit C:/Users/VaVa/Desktop/travel-concierge-ai/tests/contract -q --tb=short --show-capture=no -p no:cacheprovider --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ygZWjV/3e-qualification-20261222/pytest
& .\tmp\milestone-3e-accounts\editable-check\Scripts\python.exe -B tmp/milestone-3e-accounts/qualification-20261222/live-runner.py --directory tmp/milestone-3e-accounts/qualification-20261222/live-run --evidence-directory docs/engineering-log/evidence/milestone-3e-account-qualification-20261222/live-run
```

The first command's cwd is the external `3e-qualification-20261222` directory;
its interpreter was invoked by absolute path. The disposable live runner differs
from the unchanged repository runner only in its explicit repository/retained
output locations. Its allocation and migration guards are unchanged and its
source identities are retained. The sealed original collection was not extended.

Docker was unavailable in and outside the sandbox. Desktop status confirmed no
running instance. The supported existing Desktop startup was requested; the exact
original stopped PostgreSQL container was then inspected and started. Pinned
image, named volume, loopback binding, system ID and roles matched before fresh
allocation. No container, volume or database was recreated/deleted. The fresh
application/legacy/constraints OIDs are **40970 / 40971 / 40972**, owner
`tc_migration`, purpose `milestone-3e-accounts`. Old targets were never upgraded.

Wheel dependency installation into a new venv failed offline because cached
`markupsafe==3.0.4` was unavailable, including outside the sandbox. No external
download or version change was used. A new disposable wheel environment was
seeded read-only from the prior wheel environment's installed dependencies,
excluding all project packages; package names/versions matched before the new
wheel was installed without dependency resolution. Its 38-distribution health
check passed. This verifies the new wheel, not a fresh cached dependency install.
Earlier failure output remains retained, not overwritten or counted as success.

The updated wheel SHA-256 is
`02c2af107c17d61f6663b4a333c36864ec380c5a1c15e4292475fbec43585c5b`.
The old final wheel remains an authentic earlier artifact; its historical hash
above was not replaced. Neither old packaging environment was reinstalled.

### Preservation and remaining gates

Current preservation/static results are recorded in the qualification collection,
not retroactively added to the original sealed manifest. The baseline prefix,
accepted authentication, original/accounts migrations, trip/API contracts,
manifests/locks, prior evidence and all 17 OPEN decisions remain protected.
No frontend/build/browser test rerun is claimed; no frontend source changed.

R1 and R2 are technically corrected and verified for owner review. Separate
independent review and independent off-device backup remain pending; this
continuation does not claim either occurred. No staging, commit, push, PR,
ownership implementation, browser forwarding, real Keycloak or later milestone
work is authorized or performed. No production-readiness claim is made.

Final closure checks: the foundation validator passed (143 directories, nine
required documents, 862 local links, 25 ignore protections; limited six-pattern
credential scan). Git working/cached whitespace checks passed. All **38,338**
files in the seven protected environments and two historical evidence roots
matched the closure's before/after hashes. All **25** pre-existing database
snapshots matched OID/owner/marker/tables/row digests and the original cluster
identity; three new allocations remain separately retained. The original
engineering-baseline byte prefix and the original sealed collection's 41 manifest
and 42 checksum entries were preserved. The final closure source inventory,
privacy-screen results, manifest/checksum readback and unchanged Git state are
recorded in the qualification collection. Backup remains pending, not completed.

## Account-evidence backup verification — 2026-12-22

The owner authorized local packaging, then reported encrypting the HANDOFF folder,
uploading it to a private Google Drive folder, downloading it and extracting it.
Codex verified the resulting local artifacts read-only. The owner's subsequent
"PROCEED" authorized this documentation record only, not Git staging/publication.
This section supersedes the earlier **pending backup** status for the two account
evidence collections within the exact verification scope below. It does not
rewrite their historical status or turn implementation checks into an independent
security audit.

### Artifact identities and actual verification

| Artifact / check | Verified local result |
| --- | --- |
| Original owner-created encrypted archive | `C:/Users/VaVa/Documents/TravelConcierge_3E_AccountEvidence_20261222.7z`, 122,256 bytes |
| Downloaded encrypted archive | `C:/Users/VaVa/Downloads/TravelConcierge_3E_AccountEvidence_20261222.7z`, 122,256 bytes |
| Encrypted archive identity | Both SHA-256 digests equal `c1164174baa1a58da29c4c934a58a01cd48ba0be987d1e08235dd582a60ba95e` |
| Physically extracted outer HANDOFF | `C:/Users/VaVa/Downloads/TC3E/HANDOFF`; 4/4 files matched the original HANDOFF exactly |
| Inner ZIP | `TravelConcierge_3E_AccountEvidence_20261222.zip`, 155,687 bytes; SHA-256 `b7e1dc78b5d5ff92534dcd14d3c4bd47614d2d1ba4e46d765818c8bb9676c5fe` |
| Inner ZIP integrity and complete readback | CRC check passed; all 111 members fully decompressed in memory and matched the local package bytes |
| Copied evidence | 108/108 files matched their bundle manifest and original repository evidence bytes |
| New packaging administration | 3/3 files matched: bundle README, manifest and checksum index |
| Bundle checksums | 110/110 entries verified; the checksum index excludes itself |
| Missing / unexpected / mismatched files | Zero |

The separate suggested `Downloads/TC3ERestore` folder was absent. Rather than
request another manual extraction or write files during the read-only check,
Codex verified every inner ZIP member in memory from the physically restored
downloaded package. **111 inner files were not separately extracted to disk in
that verification.** The earlier packaging phase had already completed a local
111-file disk restore using the same byte-identical inner ZIP, after recovering
from a Windows path-length error using a shorter disposable directory.

The [implementation collection](evidence/milestone-3e-account-foundation-20261221/)
contains 43 files: 41 manifest entries and 42 checksum entries verified. The
[qualification collection](evidence/milestone-3e-account-qualification-20261222/)
contains 65 files: 63 manifest entries and 64 checksum entries verified. Their
unchanged integrity anchors are:

| Collection | MANIFEST.json SHA-256 | CHECKSUMS.sha256 SHA-256 |
| --- | --- | --- |
| Implementation | `83aa045e0b52ba25b5c8b983253bd86a735d3f9b6eedc6bbc7ce22841ef3360e` | `a6be2d65166151dfbed5ad4a00bec6f1097947ad0d3876308e61a79593791a40` |
| Qualification | `5b8e1ffd10ba2691c4d1f594e9902dcd48f62afc06c5ff7161f54554b121d20e` | `7f4fba7f6ac75db385f963a59ddafa2136f81090aad0e9b8904d134dab997557` |

The local packaging/restore administration remains under ignored
`tmp/milestone-3e-accounts/backup-bundle-20261222-001/`; it is not a new source or
Git-staging candidate. The durable original evidence stays in the two repository
collections; the owner retains the encrypted original and reported off-device
copy. No earlier collection, archive, manifest, checksum or report was overwritten.
Retention continues under the [preservation policy](../development/EVIDENCE_PRESERVATION.md);
no cleanup/deletion is authorized.

### Scope, qualifications and current handoff

**Passed:** local content-integrity/readback verification of the owner's reported
off-device round trip for both evidence collections. This is not a full-checkout
backup, a disaster-recovery exercise or an independent authentication audit.
Google Drive upload/download, private placement and remote storage are owner
reports; Google Drive access, permissions and retention were not independently
inspected. Archive encryption settings were not assessed, and no password was
requested, read or stored. Do not infer long-term remote availability from matching
local hashes.

The historical 7,339 missing files, including 78 unavailable substantive audit
records, remain qualified and unrecovered; their loss timing/cause and original
execution provenance remain unresolved. These copies are authentic implementation
and qualification records, not reconstructed missing originals.

The backup check preserved the branch/HEAD, empty staging area, 136-path inventory
and 271-file source snapshot. No application/security tests, database/service
operations or Git writes were performed; the previously recorded 416 offline and
30 PostgreSQL passes were not rerun or relabelled as new results.

This documentation-only follow-up changes only this baseline and
[project continuity](../development/CODEX_PROJECT_CONTINUITY.md). They are expected
post-backup documentation deltas relative to the sealed qualification source
snapshot; that snapshot and the verified archives remain unchanged. This new
record was not part of the earlier archive. All application, migration, dependency,
test, approved-decision and original evidence hashes remain protected. Separate
independent security review/owner acceptance and operation-specific Git authority
remain distinct gates. No staging, commit, push, PR, ownership, provider activation
or later-milestone work is authorized by this record.
