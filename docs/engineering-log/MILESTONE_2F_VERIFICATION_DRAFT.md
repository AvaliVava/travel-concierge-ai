# Milestone 2F: final verification and PR-readiness draft

Reconciled: **2026-12-03**. Current status: **final verification evidence passed
independent review; documentation reconciliation awaiting owner review and Git
authorization**. The owner reports that the 2F supplement's test results,
preservation, packaging verification and 74-file inventory are consistent.
The earlier Docker outage is a **historical failed preflight**, not a current
blocker. No production readiness or publication permission follows.

Only this Git-visible report, the ignored PR description and its derived inventory
hashes change. This reconciliation runs documentation, foundation and Git checks
only. It does not rerun application tests, migrations, SQL checks or Docker
commands. The outcomes below come from already executed, independently reviewed
2F evidence.

## Final verification outcome after Docker recovery

The first attempt stopped before allocation because Docker's Linux engine was
unavailable. After the owner started the existing engine/container, read-only
identity and data-preservation checks passed. Only then did the authorized fresh
suite allocate three new test databases. No historical identity was changed or
bypassed; the saved preservation records agree before/after apart from timestamps.

| Verification | Accepted result and provenance |
| --- | --- |
| Offline unit/contract suite | Earlier 2F: **194 passed**, 1 HTTPX deprecation warning in **12.38s**, exit 0. JUnit has 194 tests, zero failures/errors/skips, 12.334s suite time. Not rerun during live resumption or reconciliation. |
| Fresh PostgreSQL/integration/migration suite | Resumed 2F: **28 passed**, 1 existing warning in **19.40s**, exit 0. Run **c2c80a8a08314116b5cdf2734a8f2898**, normal order; 84 passing setup/call/teardown phases. |
| Composition of the 28 | 24 E3-E7 cases, one separate migration round trip and three unchanged 2D regressions. The four migration-marked cases are a subset, not extra executions. |
| Packaging and lock | Earlier 2F valid-lock/build/health/outside-checkout gates passed: **34 editable/24 wheel distributions**, 29 modules, four Alembic assets, one head **20261201_0001**. Fresh wheel: 37 entries/33 matching source payloads. |
| Installed-wheel live drift | Resumed 2F, outside checkout on migration OID **24587**: exit 0, **No new upgrade operations detected.** No schema change. |
| Historical reproducibility | Two preserved 2E suites each passed 28 tests in exact reverse orders. These are historical; resumed 2F is an additional fresh run. |

The executed fresh-suite command was:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/verification-2f-20261203 --order normal
```

This records the earlier authorized execution; it is not run for reconciliation.
The earlier offline/package commands and exact versions remain below.

### Preserved cluster, data and fresh allocation identities

- Container `travel-concierge-ai-local-postgres-1`, ID
  `a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b`.
- Image `postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`,
  platform **linux/amd64**; Docker Linux engine **29.9.3**.
- Volume `travel-concierge-ai-local-pg18-data`: same creation identity, labels and
  mount `/var/lib/postgresql`. PostgreSQL system identifier **7714354641624707115**;
  server **18.7 (Debian 18.7-1.pgdg13+5)**; binding **127.0.0.1:5432 only**.
- Development `travel_concierge_dev`, OID **16387**, owner **tc_migration**:
  same ACL and intentionally empty, unmigrated schema; no writes or downgrades.
- Original 2D OIDs **16394/16411** retain their names, owners, markers, supported
  revision and one original synthetic row each, with matching complete row hashes.
  All nine earlier 2E allocations retain expected identities and zero rows.
  These **11 earlier allocations** are distinct from the three fresh ones below.
- Container creation/initdb remain historical **2026-12-01** events. The owner's
  **2026-12-03T13:16:34.211381108Z** start logged **Skipping initialization** at
  **13:16:34.586536836Z**. No new initialization was observed; the start timestamp
  stayed unchanged through verification. This conclusion uses retained logs and
  actual read-only SQL/catalog checks at that time, not new resource queries here.

All fresh allocations are owned by **tc_migration** in the verified cluster:

| Purpose | Database | OID | Allocation ID |
| --- | --- | --- | --- |
| application | `travel_concierge_test_cd274977b1a740f592bf97e5585d47fb` | **24586** | `e3f84eaaadb34dcf9f37abc157c920ec` |
| migration | `travel_concierge_test_9b4da27970284e7d9e0c0d0857bfc89d` | **24587** | `e9f66c0bcf2042c1aa49a62fafae3934` |
| regression | `travel_concierge_test_55998fc596f04f56a60b7a2cc1a17ce5` | **24588** | `aa3c8207662b42edaee91de3c4d2bff3` |

Each has a recorded intent, verified OID/owner and server-side marker. All three
remain retained at **20261201_0001**, with **zero application rows and zero final
connections**. All **14 test allocations** had zero final connections. Old 2D rows
remain preserved; no earlier allocation/volume was deleted, recreated, downgraded
or selected for the new suite.

### Final contract evidence and acceptance reassessment

The **original 26-criterion matrix below is preserved verbatim** as the initial
assessment. Its blocked/historical findings refer to the first Docker-unavailable
attempt. These later results supersede those time-specific findings without
changing any canonical acceptance requirement:

| Criterion(s) | Later accepted evidence |
| --- | --- |
| C1 | Real SQL/server/role identity checks passed all **23** existing validation groups; original preflight record matched exactly. |
| D2-D3 | Empty upgrade, exact schema/head, table removal and synthetic-row loss at downgrade, empty re-upgrade and drift checks passed in fresh owned disposable targets. |
| D4-D5 | Narrow runtime grants; six forbidden operations rejected with **42501**. POST **201/Location**, matching GET **200**, correct-schema readiness **200**, missing-schema **503**. |
| E3 | Request backend PID **1098**, independent PID **1099**: committed row matches; disposed/recreated app returns identical fields; no savepoint override. |
| E4-E5 | Invalid inputs, literal SQL-like text and duplicates passed. Injected post-flush failure left no independently visible row; next POST **201**. Null/empty/overlength constraint states **23502/23514/22001**, with session recovery. |
| E6-E7 | Missing/incorrect revision and unavailable backing state fail closed; liveness independent. Pool exhaustion readiness **503 in 1.0137s**, recovery 200. **50ms** statement timeout **57014** for readiness/POST/GET, sanitized 503 and recovery. Nonlistening loopback port **59942** returned readiness **503 in 2.0123s**, within the local five-second allowance; no shared service stopped. |
| E8 | Both historical reversed 2E runs preserved; fresh 2F adds **28 clean test boundaries**, zero leaked rows/API or idle-transaction connections. |
| F3 | Fresh live execution and resource-preservation evidence now exist; the former engine-availability blocker is **cleared**. |
| P3 | Valid-lock consistency/installed health passed. Both 2F scratch negative checks remain **inconclusive**, not passed, because offline resolver metadata was missing. Historical accepted 2B negative evidence remains distinct. |

The owner reports independent evidence review passed. No unresolved blocking
implementation or fresh-live verification defect remains identified in that
reviewed evidence. P3 is not relabeled fully reverified. Production use and Git
publication remain separately gated.

### Remaining limitations and provenance

- The stale-lock negative diagnostic needs suitable populated resolver metadata
  for a conclusive new result; no cache/dependency changes are authorized here.
- Local Windows AMD64/Python 3.11/PostgreSQL evidence only, with the existing HTTPX
  warning. Broader compatibility/load, production security/TLS, hosted CI and
  remote-main freshness remain unverified.
- The harness pins historical local preflight/container identity, not a portable
  fresh-clone/CI bootstrap. CREATEDB is cluster-wide; local host/Docker/bootstrap
  administrators are trusted. Retained databases consume storage; deletion is
  separately gated. Downgrade destroys synthetic data.
- Development remains intentionally unmigrated/not ready. Readiness is a bounded
  schema/connectivity check, not a full security audit or production latency SLO.
- Existing derived source/package-audit heading display has UTF-8-as-CP1252
  mojibake; the actual specification headings/order and source bytes are intact.
  No separate resumed wheel stdout exists; its accepted report/recorded exit
  result remains the evidence. Neither record is rewritten here.
- Authentication, frontend, agents, suppliers, booking/payments, cloud and later
  capabilities stay deferred. All **17 OPEN entries**, original sequence and
  **26 criteria** remain; OPEN-14 is only partially decided. Older scope wording
  elsewhere is historical and outside this documentation-only edit.

Optional local details: [resumed report](../../tmp/milestone-2f/resumed/MILESTONE_2F_RESUMED_VERIFICATION.md),
[fresh summary](../../tmp/milestone-2e/verification-2f-20261203/summary.json),
[acceptance details](../../tmp/milestone-2e/verification-2f-20261203/acceptance-evidence.json),
[preservation checks](../../tmp/milestone-2f/resumed/after/preservation-before.json).
The results, identities and limits needed to understand the final outcome are
stated above; ignored records are supporting detail, not a reading prerequisite.

### Documentation reconciliation and inventory

Before editing, all **182 Git-visible hashes** matched the accepted final source
snapshot, the accepted supplement's **49 payload hashes** matched exact local
copies, and all **79** earlier evidence hashes matched. Branch, HEAD and index
were unchanged, with no staging/conflicts. The review ZIP stays unchanged.
Original source-final/preservation records remain the historical pre-reconciliation
snapshot; their unchanged-source claims apply to their own earlier execution.

The [proposed inventory](../../tmp/milestone-2f/proposed-inventory.json) is
recalculated for all **74 paths**, including this report's updated size/hash.
The [staging allowlist](../../tmp/milestone-2f/proposed-paths.txt) stays unchanged:
**12 tracked modifications, 62 untracked additions**, no deletions or staged paths.
Only this report changes among the 182 Git-visible files; implementation, tests,
migrations, accepted specifications and earlier baselines remain untouched.

Only non-destructive documentation/foundation/Git checks run for reconciliation:

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

Their actual results and preservation checks are reported in the owner handoff.
No application test or runtime-resource check is rerun or newly claimed.

## Historical initial 2F opening record

The following initial status and original verification sections preserve the
failed preflight and proposed recovery as history; they do not override the final
outcome above. PR material/owner gates below are reconciled. The original
26-criterion matrix and original test observations remain intact.

Recorded: **2026-12-03**. Status: **offline verification completed; fresh live
verification blocked; pending independent review**. This is a draft review
handoff, not Milestone 2 acceptance, a submitted PR or production readiness.

The owner states checkpoints 2A-2E passed independent review and authorizes only
2F verification and PR preparation. That later explicit instruction takes
precedence over the older current-2E wording in existing documents under their
authority rule. No implementation or migration-history correction is made here.
Only this Git-visible document is created; prior source and evidence are preserved.
No stage, commit, push, merge, branch change, PR, deployment or Milestone 3 work.

Authority: the complete [Foundation Specification](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[AGENTS](../../AGENTS.md), [ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
[ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md),
[accepted specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md),
[2B](MILESTONE_2B_BASELINE.md), [2C](MILESTONE_2C_BASELINE.md),
[2D](MILESTONE_2D_BASELINE.md), [2E](MILESTONE_2E_BASELINE.md),
[local setup](../development/LOCAL_SETUP.md), [contribution rules](../../CONTRIBUTING.md)
and the owner's current task. These documents were read before the audit.
Foundation sections 12-13 and contribution rules permit this engineering evidence
and a local reviewable PR draft. Approval and release authority remain with the owner.

## Original preflight and comparison base

- Branch: `feat/milestone-2-api-database`.
- HEAD and local `main`: `1ebe7e308dc904bc8e32db06beb5db40b3e803cf`; identical. `git diff main...HEAD`
  has no committed changes. The proposed PR consists of the working-tree changes
  and explicitly enumerated untracked files. No remote fetch was run, so remote
  branch freshness is not claimed.
- Initial status: **12 tracked modifications, 61 untracked paths**, no staged
  paths, deletions or unmerged index entries. Initial index SHA256:
  `05ff0298184494eb9a6a1609bc39cbfc4eb289d5fd270e169582a6c58bcc703f`.
- All **181 Git-visible files** matched the existing final 2E source snapshot
  before verification. Initial hashes/status and **79 prior evidence-file hashes**
  are retained in [repository-before.json](../../tmp/milestone-2f/repository-before.json).
- Existing uncommitted 2B-2E implementation, approved revision and evidence were
  not edited. Generated build/cache/report outputs remain Git-ignored.
- The exact 26 criteria, 2B-2F sequence and all 17 OPEN rows are retained. The
  Foundation Specification remains SHA256 `587a67264e5de587a2e74cd382101f68e15d4c400e70b49f9ead0cd879ec1ac6`.
  OPEN-14 retains only its previously approved Python API/database partial decision.

## Original implementation audit against approved contracts

| Boundary | Independently inspected implementation and current evidence |
| --- | --- |
| Packaging | [pyproject.toml](../../pyproject.toml) explicitly maps four existing roots and 11 packages; [uv.lock](../../uv.lock) matches 34 installed editable versions. No source relocation, path injection or extra layer. |
| Factory/lifecycle | [main.py](../../services/api/app/main.py) validates explicit settings, registers only the intended routers/errors and builds no global resources. [lifespan.py](../../services/api/app/lifespan.py) offloads creation/disposal; partial construction cleanup is in the resource factory. Tests exercise repeat/failure cases. |
| Configuration/secrets | [config.py](../../packages/shared/config.py) permits local/test modes, complete PostgreSQL/Psycopg loopback DSNs and finite limits. Optional files are explicit; factory diagnostics are sanitized. [database_targets.py](../../packages/shared/database_targets.py) adds strict command/test target identity. Example values remain empty. |
| Local database | [Compose](../../infrastructure/docker/compose.postgres.yaml) pins PostgreSQL 18.7 trixie linux/amd64, loopback IPv4 binding, explicit external volume, PG18 data directory, restart=no and authenticated SQL health. [initialization](../../infrastructure/docker/init-local-postgres.sh) separates roles and creates no application tables. Current running state is unverified. |
| Transactions | [session.py](../../database/session.py) creates lazy per-process resources with bounded pool/driver settings. [request sessions](../../services/api/app/api/dependencies.py) rollback/close; [POST orchestration](../../services/api/app/api/v1/trips.py) explicitly commits before success. Repositories flush/refresh and return frozen domain data without committing. |
| Domain and schemas | [domain contract](../../packages/domain/trips/__init__.py) has no HTTP/ORM imports. [schemas](../../packages/shared/schemas/trips.py) enforce strict trimmed 1-120-codepoint labels and exactly id/label/aware UTC timestamp; extra request fields are forbidden. |
| Metadata/migrations | [model](../../database/models/trips.py) and [revision](../../database/migrations/versions/20261201_0001_trip_drafts.py) define only UUID primary key, VARCHAR(120), named length check and TIMESTAMPTZ CURRENT_TIMESTAMP. [runner](../../database/migration.py) requires the separate DDL target and recorded exact OID/owner/marker; raw online Alembic is refused without guarded connection. No startup migration. |
| Grants | Revision grants only schema USAGE, trip SELECT/INSERT and version SELECT to tc_api. Migration owner administers schema; allocator CREATEDB is cluster-wide and explicitly documented, not prefix-enforced. Live role/grant state was not refreshed. |
| HTTP and errors | Only GET /health/live, GET /health/ready, POST /api/v1/trips and GET /api/v1/trips/{trip_id} appear in OpenAPI. Location/UTC projection/error status/Allow/request-ID tests pass. CORS is absent. The accepted 2E 42P01-to-503 correction is unchanged. |
| Readiness | [probe](../../database/readiness.py) obtains/releases its own connection, checks SELECT 1, exact single packaged head, expected columns/default/constraints and SELECT access. It performs no DDL and returns false on failure. This narrow readiness check is not a full security/schema audit. |
| Isolation and evidence | [live fixture](../../tests/integration/conftest.py) uses lazy explicit targets, exact allocation checks, sequential outer-transaction/savepoint isolation, separate real committed proof and migration targets. [runner](../../automation/validation/run_postgres_tests.py) retains databases, requires an absent path under tmp/milestone-2e and compares a pinned historical preflight record. |
| Tests | Unit/contract code and live migration/commit/rollback/fault assertions were inspected. The current offline run includes all 194 cases; historical raw live outcomes were cross-checked, not inferred from earlier acceptance prose. No SQLite substitute. |

No blocking application defect was reproduced in 2F. The current live-verification
blocker is environmental; the P3 negative-check limitation is separately recorded.

## All 26 acceptance criteria

`Verified 2F` refers to this checkpoint's execution/inspection. `Historical`
means actual prior records and test assertions were reviewed but the associated
PostgreSQL behavior was not re-executed now. An earlier acceptance statement is
not counted as a current runtime pass. Canonical criterion wording is unchanged
in the accepted specification; this table reconciles evidence without redefining it.

| ID | Current assessment | Implementation/evidence and limits |
| --- | --- | --- |
| P1 | Verified 2F | Existing isolated editable installation imports outside checkout with Python -I; no path injection. |
| P2 | Verified 2F | Fresh 37-entry wheel; four roots, 11 regular packages, 29 modules and four migration assets. All 33 package/resource payloads match source and the existing non-editable installation; outside-checkout smoke passes. |
| P3 | Partial 2F | Current lock check passes and all 34 editable distributions match locked versions; 34/24 distribution health checks pass. Two scratch stale-metadata attempts are inconclusive because the fresh offline cache cannot resolve setuptools. The successful stale-lock refusal is earlier 2B evidence, not a new 2F pass. |
| P4 | Verified 2F | Outside-checkout import guards observe zero configuration reads, network activity or database resource construction; versions and limited credential scan recorded. |
| B1 | Verified 2F | Offline configuration cases reject missing/malformed DSNs, production mode and invalid limits; factory diagnostics omit inputs. |
| B2 | Verified 2F | Repeated lifespan, partial construction, startup/shutdown error and session cleanup cases pass; lifecycle smoke passes in both installed environments. |
| B3 | Verified 2F | Exact liveness 200 body, with probe/session use prohibited in the corresponding offline test. |
| B4 | Verified 2F | Explicit Boolean probes cover success/failure/exception/non-Boolean values; default/unavailable backing state remains 503. |
| B5 | Verified 2F | Unit/contract checks cover strict labels, UUIDs, JSON, response projection, 404/405/Allow, error envelopes, generated IDs and OpenAPI scope. |
| C1 | Historical; fresh blocked | 2C's 23 SQL validation groups and 2E preflight report reviewed. Current Docker engine cannot be queried; no fresh SQL/server/role identity evidence. |
| D1 | Verified 2F | Installed resources, offline heads/history/SQL and target guards pass; exactly one head 20261201_0001, unchanged initial revision. |
| D2 | Historical; fresh blocked | Both retained 2E regression reports record empty upgrade and exact schema checks. Their source assertions were reviewed; no 2F upgrade was run. |
| D3 | Historical; fresh blocked | Both 2E runs record downgrade/table absence, committed synthetic-row loss, empty re-upgrade and drift checks. No old database was reused or downgraded. |
| D4 | Historical; fresh blocked | Migration grants and negative tests reviewed. Earlier PostgreSQL evidence has six actual 42501 denials and narrow runtime grants; no fresh live privilege check. |
| D5 | Historical; fresh blocked | Current offline HTTP contracts pass; prior live POST 201/Location and matching GET 200 records reviewed. No fresh live POST/GET. |
| E1 | Verified 2F | Offline validation/domain/repository boundaries, redaction, request IDs, OpenAPI and protected live collection cases pass. |
| E2 | Verified 2F | ASGI transaction-order spies prove commit completion before 201, cleanup on faults and no automatic uncertain-write retry. |
| E3 | Historical; fresh blocked | Raw 2E evidence checked: different request/independent backend PIDs, same persisted fields and recreated application, without savepoint override. |
| E4 | Historical; fresh blocked | 2E raw outcomes and source cover no-row invalid requests, missing 404, literal SQL-like text, duplicate labels and Unicode bounds. Current offline equivalents pass. |
| E5 | Historical; fresh blocked | Both 2E records independently prove failed flushed row absent and next request 201; constraint states 23502/23514/22001 and recovery inspected. |
| E6 | Historical; fresh blocked | 2E missing/revision/credential/pool/statement-fault evidence inspected; offline fail-closed readiness and error mappings pass now. |
| E7 | Historical; fresh blocked | Earlier controlled refusal: 503 in 2.0043s and 1.9967s, below five seconds. No new live refusal run and no production latency claim. |
| E8 | Historical; fresh blocked | Raw node lists are exact reverses; each run has 28 passed calls, 84 passed phases and 28 clean function boundaries, with three empty/disconnected targets. No fresh allocation/run. |
| F1 | Verified 2F | Git-visible source, proposed inventory, empty example, known credentials, common patterns, binary/conflict checks and four-route OpenAPI reviewed; no excluded feature or production configuration added. |
| F2 | Verified 2F | 194 offline passes, unchanged implementation/import boundaries, current packaging and static checks, commands and limitations recorded. Current task adds only this source document. |
| F3 | Blocked | Historical complete integration/migration/data-loss evidence reviewed, but required fresh 2F PostgreSQL execution and current resource preservation cannot be established while the engine is unavailable. Do not declare Milestone 2 verified. |

## Original verification commands and results

Commands ran from the repository root unless an outside path is shown. Existing
checkpoint interpreters/tools were reused; no dependency installation or owner
virtual-environment replacement was performed.

```powershell
git branch --show-current
git rev-parse HEAD
git rev-parse --verify main
git status --short --untracked-files=all
git ls-files --unmerged
git diff --cached --name-status
git diff main --name-status
git diff main...HEAD --stat
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py preflight
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py verify
docker --context desktop-linux context inspect desktop-linux --format '{{json .Endpoints.docker.Host}}'
docker --context desktop-linux info --format 'OSType={{.OSType}} Architecture={{.Architecture}} ServerVersion={{.ServerVersion}}'
docker desktop status
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/unit tests/contract -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-rcBfTf/milestone-2f-offline' --junitxml tmp/milestone-2f/offline-tests.xml
```

Git preflight commands succeeded with no conflicts/staging. The two local
PostgreSQL checks exit **1**, sanitized category `docker_command_failed`.
Docker context metadata names the expected local Linux pipe, but `docker info`
exits **1** because that pipe does not exist. The Desktop status probe supplied
no conclusive usable status and is not counted as passing evidence. A final
bounded metadata-only probe confirms the same failure; see
[docker-preflight-failure.json](../../tmp/milestone-2f/docker-preflight-failure.json).
No startup/restart/stop command was issued. No cluster/OID/grant identity mismatch
was demonstrated; those identities cannot be queried while the engine is absent.

Offline pytest: **194 passed, 1 warning in 12.38s**, exit **0**, no failures or
skips. The [JUnit report](../../tmp/milestone-2f/offline-tests.xml) records 194,
zero errors/failures/skips and 12.334s suite time; pytest's console wall summary
includes slightly different timing. The visible warning is Starlette's existing
HTTPX deprecation. No HTTPX2 or other dependency was introduced.

**Fresh 2F live tests: not executed, blocked before allocation.** This is not
a skipped or successful suite. No new test database, migration or synthetic row
was created. Do not reuse old allocation manifests as fresh-run evidence.

### Packaging, lock and dependencies

```powershell
$env:UV_CACHE_DIR='C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-rcBfTf/milestone-2f-uv-cache'
$env:UV_PYTHON_DOWNLOADS='never'
& .\tmp\milestone-2b\tools\Scripts\uv.exe --version
& .\tmp\milestone-2b\tools\Scripts\uv.exe lock --check --offline
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/editable/Scripts/python.exe
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/wheel/Scripts/python.exe
& .\tmp\milestone-2b\tools\Scripts\uv.exe build --wheel --offline --no-build-isolation --python tmp/milestone-2b/editable/Scripts/python.exe --out-dir tmp/milestone-2f/dist *> tmp/milestone-2f/build-output.txt
$buildExit=$LASTEXITCODE
```

All exit **0**. uv is **0.13.8** (`3d97a6aad`, 2026-11-12), Python **3.11.9**,
setuptools **84.2.1**. Lock consistency resolves the same 34 packages; installed
health checks pass for 34 editable and 24 wheel distributions. Project metadata
and lock are byte-identical to the reviewed 2E source. No registry access or
new install was required. Fresh build SHA256:
`c5e59aeca7a4c94d24b29f9b6b79f1aad3c24795c52ec86859d406e804af1d5b`.

The fresh wheel has **37 entries**, exactly the four approved roots plus metadata.
Its **29 Python modules and four migration resources** match both repository
source and the existing installed wheel environment byte-for-byte. That existing
non-editable installation was verified as-is; no new install is claimed.

```powershell
Push-Location -LiteralPath 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-rcBfTf/milestone-2f-outside'
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2f/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --smoke
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/wheel/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2f/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --require-wheel-install --smoke
Pop-Location
& .\tmp\milestone-2b\editable\Scripts\python.exe -I -B -m travel_concierge_database.migration heads
& .\tmp\milestone-2b\editable\Scripts\python.exe -I -B -m travel_concierge_database.migration history
```

All exit **0**. Both outside-checkout gates verify 29 modules, four assets,
zero import configuration reads/network activity/database construction,
startup/cleanup, liveness **200** and fail-closed readiness **503**. Wheel imports
resolve inside its own site-packages. Installed offline SQL renders the approved
table/grants. One head **20261201_0001**, base parent; no revision or asset changed.
No online upgrade/downgrade/drift command was run during 2F.

Scratch stale-lock attempts copied metadata/lock under new ignored directories,
changing only AnyIO's lower bound or the copied project version respectively:

```powershell
& .\tmp\milestone-2b\tools\Scripts\uv.exe sync --locked --dry-run --offline --project tmp/milestone-2f/stale-lock --python 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe'
& .\tmp\milestone-2b\tools\Scripts\uv.exe sync --locked --dry-run --offline --project tmp/milestone-2f/stale-project-version --python 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe'
```

Each exits **1**, but the category is **missing offline resolver metadata for
setuptools**, not a lock-specific rejection. Both are **inconclusive**, not
passed negative checks. No scratch environment was created or real lock changed.
See [attempt output](../../tmp/milestone-2f/stale-project-version-output.txt) and
[classification](../../tmp/milestone-2f/stale-lock-verification.json).
2B's previously recorded successful stale-lock diagnostic remains historical.

An initial scratch audit incorrectly assumed every FastAPI route registration
has `.path`; this FastAPI version includes an internal router object. The audit
was corrected to inspect generated OpenAPI; source was unchanged. The first
stale-lock invocation then encountered a missing scratch directory because that
audit had stopped before creating it; its exit 2 is not negative-check evidence.
These inspection-script errors are not application regressions or concealed passes.

Exact editable distribution versions (also checked against the lock):

| Distribution | Version |
| --- | --- |
| alembic | 1.20.1 |
| annotated-doc | 0.0.6 |
| annotated-types | 0.8.0 |
| anyio | 4.16.0 |
| certifi | 2026.10.23 |
| click | 8.5.1 |
| colorama | 0.4.6 |
| fastapi | 0.163.1 |
| h11 | 0.16.0 |
| httpcore | 1.0.9 |
| httpx | 0.28.1 |
| idna | 3.20 |
| iniconfig | 2.3.1 |
| mako | 1.4.3 |
| markupsafe | 3.0.4 |
| opentelemetry-api | 1.45.2 |
| packaging | 26.3 |
| pluggy | 1.7.0 |
| psycopg | 3.3.9 |
| psycopg-binary | 3.3.9 |
| pydantic | 2.14.3 |
| pydantic-core | 2.50.4 |
| pydantic-settings | 2.16.3 |
| pygments | 2.21.0 |
| pytest | 9.2.0 |
| python-dotenv | 1.2.4 |
| setuptools | 84.2.1 |
| sqlalchemy | 2.1.8 |
| starlette | 1.10.0 |
| travel-concierge-backend | 0.1.0 |
| typing-extensions | 4.16.0 |
| typing-inspection | 0.4.5 |
| tzdata | 2026.6 |
| uvicorn | 0.54.0 |

## Historical 2E evidence inspected during initial 2F

The retained [2E raw reports](../../tmp/milestone-2e/run-1/summary.json) and
[reverse run](../../tmp/milestone-2e/run-2/summary.json), actual per-test outcomes,
allocation records, independent-commit/fault evidence and test source were checked.
The [review summary](../../tmp/milestone-2f/historical-evidence-review.json)
explicitly labels them historical; no present resource state is inferred from them.

| Historical run | ID | Observed original results / reviewed detail |
| --- | --- | --- |
| 2E run 1 | f452972698a84083b4fc6e760098d01b | 28 passed; 84 passed setup/call/teardown phases; 28 clean boundaries; request PID 42025 versus independent 42026 |
| 2E run 2 | be26a39ae1a9492192a7f411275c5b90 | 28 passed, exact reversed 28-node order; 84 passed phases; 28 clean boundaries; request PID 42508 versus independent 42509 |

Each original summary has three retained, empty, disconnected targets; E3 uses
no savepoint override, recreated-app fields match, injected failed-row absence
is independently observed and the next POST is 201. Constraint SQLSTATEs are
23502/23514/22001. Both records include pool recovery, 50ms statement cancellation
57014, controlled refusal and migration synthetic-row loss/empty re-upgrade/drift.
The original missing-schema diagnostic and narrow 42P01 correction remain
documented and preserved. No failed original record was replaced or relabeled.

Expected retained cluster: system ID **7714354641624707115**, container
`travel-concierge-ai-local-postgres-1`, ID
`a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b`,
volume `travel-concierge-ai-local-pg18-data`, PostgreSQL 18.7 trixie linux/amd64,
image manifest `sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`,
binding `127.0.0.1:5432`. These are expected historical identities, **not a new
confirmation of current server health or storage state**.

Development plus old 2D OIDs **16394/16411** and all nine 2E allocations were
not selected for writes or migrations. Their exact recorded names/OIDs/markers
remain in the unchanged 2D/2E logs and raw allocation records. Prior evidence
file preservation is hash-checked. Actual database rows, current OIDs/ownership,
connections and volume contents cannot be re-read with the engine unavailable.
No Docker resource mutation, restart, deletion or attempt to repair it occurred.

## Original final repository/security checks

<!-- FINAL_RESULTS_START -->
Executed after creating the draft and its explicit proposed inventory:

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git check-ignore -v .venv/ .env infrastructure/docker/.env.local-postgres tmp/
git diff --check
git status --short --untracked-files=all
git ls-files --unmerged
git diff --cached --name-only
```

All exit **0**. Foundation validator **PASS**: **143** blueprint directories,
**9** required documents, **565** local Markdown links, **25** ignore protections,
empty example values and **182** Git-visible files scanned with **six** limited
credential-pattern groups. Ignore checks confirm the owner environment, local
environment files and temporary outputs are protected. The proposed inventory
explicitly includes Git-visible uv.lock and all four actual migration assets.

`git diff --check` is clean; explicit whitespace/conflict/credential checks also
cover the new untracked draft. All **181 pre-existing source hashes** and **79
earlier evidence hashes** match preflight. Only this new source document is added.
The complete Foundation Specification, accepted criteria/sequence, OPEN rows,
lock, implementation and migration assets remain byte-identical. A known-value
scan for the four existing local credentials finds zero matches in Git-visible
files. No generated binary/private configuration belongs to the proposed set.

Expanded status is **12 tracked modifications and 62 untracked paths**, no
deletions, staged paths or unmerged entries. Branch, HEAD, local main and index
hash are unchanged. Final per-path hashes, status and preservation outcomes are
retained under ignored tmp/milestone-2f for owner review; they do not add source
changes or replace earlier evidence. No online vulnerability scan is claimed.
<!-- FINAL_RESULTS_END -->

The source audit reports no binary/conflict/trailing-whitespace candidate in the
181 pre-existing Git-visible files. Largest file: Foundation Specification,
**48,152 bytes**. No wheel, cache, environment file with credentials, DB file,
test report or old review ZIP belongs to the proposed commit set. Empty
[.env.example](../../.env.example) is deliberate. Actual secrets remain ignored.
Known-value/pattern scans are limited detection, not a vulnerability assessment.
The [source/package audit](../../tmp/milestone-2f/source-packaging-audit.json)
records the four-route scope and exact versions/payload matches.

## Original blockers, limitations and minimum remedies

**Historical section:** the outage/recovery proposal below describes the initial
attempt only. The preservation gate and fresh suite subsequently passed;
cache/harness and production limitations remain as stated above.

### Original live-verification gap (cleared after recovery)

**F3 is not satisfied for final 2F handoff.** Reproduce with the exact
`docker --context desktop-linux info --format ...` command above: exit 1,
missing local engine pipe. The guarded PostgreSQL preflight/verify therefore
fail before allocation. Fresh integration/migration and current DB preservation
cannot be claimed. No blocking product defect is currently demonstrated.

Minimum proposed remedy for owner review: restore the existing Docker Desktop
Linux engine, then inspect the recorded container/image/volume/labels and run
the unchanged read-only preflight/verify. Do not recreate resources or rerun init.
If the container is stopped or any identity differs, stop for a specific reviewed
recovery plan. Do not replace historical manifests or weaken the guard. Once
the intended healthy cluster is verified, choose a **new absent** path under
`tmp/milestone-2e`, such as `verification-2f-20261203`, and run the existing
sequential suite. The runner's current directory policy excludes tmp/milestone-2f.
Record fresh allocation name/OID/owner/marker/cluster, results and preservation
before final acceptance. The example directory has **not** been created here.

If the current report differs from historical
[database-before.json](../../tmp/milestone-2e/database-before.json), do not forge
or overwrite that record. Separately propose an explicit immutable preflight input
and current identity validation for the runner, preserving all old evidence; any
harness change requires owner review first. No stale identity has been proved
now because live identity is unavailable.

### Non-blocking engineering limits

- Local Windows AMD64/Python 3.11 only; no wider compatibility/load or production
  image/security assessment. HTTPX deprecation remains visible.
- CREATEDB is cluster-wide; host/Docker/bootstrap administrators remain trusted.
  No TLS, authentication/ownership, production sizing or public exposure is approved.
- Migration runner exposes only recorded disposable targets, not development
  migration. Development intentionally remains unmigrated/not ready. Downgrade
  removes all draft rows; re-upgrade restores schema, not data. Alembic drift and
  readiness checks have documented limits.
- No automatic write retry after uncertain commit. No commerce reconciliation
  guarantee or service SLO follows from the local refusal test.
- Databases are retained and consume local storage; deletion remains separately gated.
- Existing README/AGENTS/ADR/spec/setup/contribution/limitation current-scope text
  still says 2E/2F pending. It is superseded by the owner's current instruction and
  this dated draft, not rewritten during verification. Historical baseline wording
  is appropriate. A later minimal documentation update can link the final reviewed
  2F outcome; technical criteria, OPEN rows and Foundation must remain untouched.

### Original environment reproducibility limits

- Live harness pins a historical preflight JSON and literal container ID; it is
  not a portable fresh-clone bootstrap or CI service. No current allocation occurred.
- A fresh offline uv cache lacks registry metadata for a changed dependency graph.
  Current reviewed lock/build/import/health checks pass, but the two new stale-lock
  negative attempts cannot classify lock behavior. Minimum proposed remedy: reuse
  a verified populated cache or separately authorize populating an isolated cache,
  then repeat the scratch check without editing the real metadata/lock or owner env.
- Earlier temporary-directory paths in logs are historical; current command paths
  above use the new sandbox. Remote-main freshness, installed GitHub CLI/account
  access and hosted CI status were not checked; no network publication occurred.

### Deliberately deferred capabilities

Frontend and identity; authenticated trip ownership/delegation; agents, LangGraph,
RAG/MCP; suppliers and real inventory; booking, payment, approvals/refunds; AWS,
production security/operations, CI/release gates and broader MVP design remain
outside Milestone 2. All 17 OPEN identifiers remain; OPEN-14 is only partially
decided. No further technology/provider/product decision is introduced.

## Proposed PR materials — prepared locally, not submitted

**Proposed title:** Add local FastAPI and PostgreSQL persistence foundation

The reusable [PR description](../../tmp/milestone-2f/PR_DESCRIPTION.md) below
now reflects the final independently reviewed evidence. The original blocked PR
text remains in the accepted archive. Submission still needs separate explicit
owner authorization.

```markdown
## Problem and behavior

The repository needs an inspectable local HTTP-to-PostgreSQL foundation before
identity, agents or supplier features. This change adds an injectable FastAPI
service, locked Python packaging, a loopback-only PostgreSQL environment and a
synthetic trip-draft create/read demonstration. A successful POST commits before
201 and returns a Location header; GET retrieves the UUID, normalized label and
UTC creation time. Liveness stays independent; readiness checks the supported
migration/schema and fails closed.

## Scope and decisions

- Accepted ADR-0002: one setuptools distribution, four mapped roots, uv lock,
  Python 3.11, synchronous SQLAlchemy/Psycopg 3 and explicit request transactions.
- Local PostgreSQL 18.7 with separate API, migration and allocation credentials;
  one packaged revision, 20261201_0001, and narrowly granted synthetic persistence.
- Unit/contract and opt-in sequential PostgreSQL tests, including independent
  commits, rollback, constraints, migration loss/recovery and controlled faults.
- Only OPEN-14's previously approved Python portion is decided; all 17 IDs remain.
- No authentication, frontend, agent, supplier, booking/payment, cloud or CI feature.

## Verification and current gate

The owner reports the final 2F supplement passed independent evidence review.
The earlier Docker outage was an initial preflight failure and is no longer the
current verification blocker. The accepted evidence records:

- Earlier 2F offline suite: **194 passed**, one existing HTTPX deprecation warning,
  exit 0. It was not rerun during the live continuation or this reconciliation.
- Fresh resumed 2F PostgreSQL suite: **28 passed**, one warning in **19.40s**,
  exit 0; run **c2c80a8a08314116b5cdf2734a8f2898**. Includes migration round trips,
  grants, POST/GET, independent commit/recreated-app proof, rollback, constraints
  and sanitized failure states.
- Three fresh allocation OIDs: **24586** (application), **24587** (migration),
  **24588** (regression), all owned by tc_migration. All three finished at
  20261201_0001 with zero rows and zero final connections.
- Original container, pinned image digest, named volume and cluster identifier
  **7714354641624707115** match the preserved baseline. Development OID **16387**
  and all **11 earlier test allocations** retain their identities and data.
  The two original 2D rows remain; all 14 test databases had zero final connections.
- Earlier 2F valid-lock and dependency-health checks passed: **34 editable/24 wheel
  distributions**. Outside-checkout editable/wheel checks passed for **29 modules**,
  four Alembic assets and one head; the fresh wheel has 37 entries/33 matching
  source payloads. The resumed installed-wheel live drift check also exited 0.
- Historical 2E reproducibility stays distinct: two isolated 28-test suites used
  exact reverse orders. The fresh 2F suite is an additional run.
- Both scratch stale-lock negative checks remain **inconclusive** because the
  offline resolver cache lacks metadata. Valid-lock consistency passed; cache
  failures are not successful stale-lock rejection tests.
- The reconciled Git-visible 2F report records the final result, preservation
  identities, original 26-criterion matrix, limitations, reviewer checklist and
  complete **74-file** proposed inventory.

## Limitations and owner gate

This is local Windows/Python 3.11/PostgreSQL evidence, without authentication,
production security/sizing, TLS, hosted CI verification or production readiness.
CREATEDB is cluster-wide; local host/bootstrap administrators remain trusted.
Downgrade destroys synthetic rows. Development remains intentionally unmigrated
and not ready. The harness pins local historical identity, not a portable
fresh-clone/CI bootstrap. Existing derived audit metadata has a heading-display
encoding artifact; the specification's actual headings/order remain intact.
No separate resumed wheel stdout exists; its accepted report/exit result remains
the evidence.

No unresolved blocking implementation or fresh-live verification defect remains
identified in the independently reviewed evidence. P3's stale-lock negative-check
limitation stays explicit; it is not relabeled as a pass. All 26 criteria and
17 OPEN entries remain unchanged; OPEN-14 is only partially decided.

Keep this PR material unsubmitted pending owner review of this documentation
reconciliation and separate explicit authorization for staging, commit and
publication. The complete report is
docs/engineering-log/MILESTONE_2F_VERIFICATION_DRAFT.md. This reconciliation runs
documentation/foundation/Git checks only, with no application tests or resources.
```

### Reviewer checklist

- [ ] Review all 74 proposed paths below, including previously untracked lock,
  package markers and all four Alembic assets; inspect actual bytes and diff.
- [ ] Confirm owner 2A-2E review statements, accepted ADRs, all 26 criteria,
  original checkpoint order and 17 unchanged OPEN rows.
- [ ] Check four roots, installed-resource/import behavior and pinned dependency graph.
- [ ] Check session ownership, commit-before-success, no repository commit,
  redacted errors/logs and independent request identifiers.
- [ ] Review the recorded successful preservation gate, fresh 28-test suite,
  retained allocations and data/resource comparisons; confirm F3 is cleared.
  No live rerun is part of this documentation reconciliation.
- [ ] Acknowledge P3's inconclusive negative-check limitation; do not relabel a
  cache failure as a passed stale-lock rejection.
- [ ] Confirm narrow role grants and destructive migration/data-loss boundaries.
- [ ] Review security/production exclusions and obsolete current-status references.
- [ ] Rerun final static/secret/index/inventory checks after any approved follow-up.
- [ ] Give separate explicit owner authorization before staging/commit/publication.

## Complete proposed PR inventory versus local main

**74 paths: 12 tracked modifications, 62 additions currently untracked, 0 deletions.**
This combines all existing 2A-2E work plus this one 2F draft; it is not 74 changes
newly made during 2F. `git diff` alone omits the untracked files. No source path
is staged. The exact owner staging allowlist is
[proposed-paths.txt](../../tmp/milestone-2f/proposed-paths.txt); final per-path
hashes are in [proposed-inventory.json](../../tmp/milestone-2f/proposed-inventory.json).
Ignored evidence/builds/private settings are excluded from both lists.

| Proposed action | Repository-relative path |
| --- | --- |
| Modified | [.env.example](../../.env.example) |
| Added (untracked) | [.gitattributes](../../.gitattributes) |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/README.md](../../automation/README.md) |
| Added (untracked) | [automation/scripts/allocate_test_database.py](../../automation/scripts/allocate_test_database.py) |
| Added (untracked) | [automation/scripts/local_postgres.py](../../automation/scripts/local_postgres.py) |
| Added (untracked) | [automation/validation/run_postgres_tests.py](../../automation/validation/run_postgres_tests.py) |
| Added (untracked) | [automation/validation/verify_python_package.py](../../automation/validation/verify_python_package.py) |
| Added (untracked) | [database/__init__.py](../../database/__init__.py) |
| Added (untracked) | [database/migration.py](../../database/migration.py) |
| Added (untracked) | [database/migrations/alembic.ini](../../database/migrations/alembic.ini) |
| Added (untracked) | [database/migrations/env.py](../../database/migrations/env.py) |
| Added (untracked) | [database/migrations/script.py.mako](../../database/migrations/script.py.mako) |
| Added (untracked) | [database/migrations/versions/20261201_0001_trip_drafts.py](../../database/migrations/versions/20261201_0001_trip_drafts.py) |
| Added (untracked) | [database/models/__init__.py](../../database/models/__init__.py) |
| Added (untracked) | [database/models/trips.py](../../database/models/trips.py) |
| Added (untracked) | [database/readiness.py](../../database/readiness.py) |
| Added (untracked) | [database/repositories/__init__.py](../../database/repositories/__init__.py) |
| Added (untracked) | [database/repositories/trips.py](../../database/repositories/trips.py) |
| Added (untracked) | [database/session.py](../../database/session.py) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../../docs/architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/decisions/ADR-0001-monorepo-architecture.md](../../docs/decisions/ADR-0001-monorepo-architecture.md) |
| Added (untracked) | [docs/decisions/ADR-0002-python-api-database-conventions.md](../../docs/decisions/ADR-0002-python-api-database-conventions.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../../docs/development/LOCAL_SETUP.md) |
| Modified | [docs/engineering-log/FOUNDATION_BASELINE.md](../../docs/engineering-log/FOUNDATION_BASELINE.md) |
| Added (untracked) | [docs/engineering-log/MILESTONE_2B_BASELINE.md](../../docs/engineering-log/MILESTONE_2B_BASELINE.md) |
| Added (untracked) | [docs/engineering-log/MILESTONE_2C_BASELINE.md](../../docs/engineering-log/MILESTONE_2C_BASELINE.md) |
| Added (untracked) | [docs/engineering-log/MILESTONE_2D_BASELINE.md](../../docs/engineering-log/MILESTONE_2D_BASELINE.md) |
| Added (untracked) | [docs/engineering-log/MILESTONE_2E_BASELINE.md](../../docs/engineering-log/MILESTONE_2E_BASELINE.md) |
| Added (untracked) | [docs/engineering-log/MILESTONE_2F_VERIFICATION_DRAFT.md](../../docs/engineering-log/MILESTONE_2F_VERIFICATION_DRAFT.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../../docs/limitations/KNOWN_LIMITATIONS.md) |
| Modified | [docs/product-requirements/PROBLEM_STATEMENT.md](../../docs/product-requirements/PROBLEM_STATEMENT.md) |
| Added (untracked) | [infrastructure/docker/compose.postgres.yaml](../../infrastructure/docker/compose.postgres.yaml) |
| Added (untracked) | [infrastructure/docker/init-local-postgres.sh](../../infrastructure/docker/init-local-postgres.sh) |
| Added (untracked) | [packages/domain/__init__.py](../../packages/domain/__init__.py) |
| Added (untracked) | [packages/domain/trips/__init__.py](../../packages/domain/trips/__init__.py) |
| Added (untracked) | [packages/shared/__init__.py](../../packages/shared/__init__.py) |
| Added (untracked) | [packages/shared/config.py](../../packages/shared/config.py) |
| Added (untracked) | [packages/shared/database_targets.py](../../packages/shared/database_targets.py) |
| Added (untracked) | [packages/shared/exceptions.py](../../packages/shared/exceptions.py) |
| Added (untracked) | [packages/shared/schemas/__init__.py](../../packages/shared/schemas/__init__.py) |
| Added (untracked) | [packages/shared/schemas/errors.py](../../packages/shared/schemas/errors.py) |
| Added (untracked) | [packages/shared/schemas/health.py](../../packages/shared/schemas/health.py) |
| Added (untracked) | [packages/shared/schemas/trips.py](../../packages/shared/schemas/trips.py) |
| Added (untracked) | [pyproject.toml](../../pyproject.toml) |
| Added (untracked) | [services/api/app/__init__.py](../../services/api/app/__init__.py) |
| Added (untracked) | [services/api/app/api/__init__.py](../../services/api/app/api/__init__.py) |
| Added (untracked) | [services/api/app/api/dependencies.py](../../services/api/app/api/dependencies.py) |
| Added (untracked) | [services/api/app/api/health.py](../../services/api/app/api/health.py) |
| Added (untracked) | [services/api/app/api/v1/__init__.py](../../services/api/app/api/v1/__init__.py) |
| Added (untracked) | [services/api/app/api/v1/trips.py](../../services/api/app/api/v1/trips.py) |
| Added (untracked) | [services/api/app/lifespan.py](../../services/api/app/lifespan.py) |
| Added (untracked) | [services/api/app/main.py](../../services/api/app/main.py) |
| Added (untracked) | [services/api/app/middleware/__init__.py](../../services/api/app/middleware/__init__.py) |
| Added (untracked) | [services/api/app/middleware/errors.py](../../services/api/app/middleware/errors.py) |
| Added (untracked) | [services/api/app/middleware/request_context.py](../../services/api/app/middleware/request_context.py) |
| Added (untracked) | [specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md) |
| Modified | [specs/features/README.md](../../specs/features/README.md) |
| Added (untracked) | [tests/conftest.py](../../tests/conftest.py) |
| Added (untracked) | [tests/contract/test_api.py](../../tests/contract/test_api.py) |
| Added (untracked) | [tests/contract/test_trips.py](../../tests/contract/test_trips.py) |
| Added (untracked) | [tests/integration/conftest.py](../../tests/integration/conftest.py) |
| Added (untracked) | [tests/integration/test_checkpoint_2d.py](../../tests/integration/test_checkpoint_2d.py) |
| Added (untracked) | [tests/integration/test_checkpoint_2e.py](../../tests/integration/test_checkpoint_2e.py) |
| Added (untracked) | [tests/integration/test_checkpoint_2e_migrations.py](../../tests/integration/test_checkpoint_2e_migrations.py) |
| Added (untracked) | [tests/unit/test_configuration.py](../../tests/unit/test_configuration.py) |
| Added (untracked) | [tests/unit/test_database_contracts.py](../../tests/unit/test_database_contracts.py) |
| Added (untracked) | [tests/unit/test_imports.py](../../tests/unit/test_imports.py) |
| Added (untracked) | [tests/unit/test_lifecycle.py](../../tests/unit/test_lifecycle.py) |
| Added (untracked) | [tests/unit/test_local_postgres.py](../../tests/unit/test_local_postgres.py) |
| Added (untracked) | [tests/unit/test_transaction_order.py](../../tests/unit/test_transaction_order.py) |
| Added (untracked) | [uv.lock](../../uv.lock) |

## Safe owner-executed staging, commit, push and PR plan

These are **unexecuted future instructions**. The live gate and independent
evidence review have passed; owner review of this reconciliation and separate
explicit Git authorization remain required. Do not use broad `git add .`,
force-add ignored files or publish secrets.
Re-prepare the explicit allowlist/hashes if approved follow-up changes the scope.

```powershell
Set-Location 'C:/Users/VaVa/Desktop/travel-concierge-ai'
if ((git branch --show-current) -ne 'feat/milestone-2-api-database') { throw 'Unexpected branch' }
if ((git rev-parse HEAD) -ne '1ebe7e308dc904bc8e32db06beb5db40b3e803cf') { throw 'HEAD changed; repeat review' }
if (@(git ls-files --unmerged).Count) { throw 'Unresolved conflicts' }
if (@(git diff --cached --name-only).Count) { throw 'Index is not empty; inspect first' }
$paths = @(Get-Content -LiteralPath 'tmp/milestone-2f/proposed-paths.txt')
$record = Get-Content -Raw -LiteralPath 'tmp/milestone-2f/proposed-inventory.json' | ConvertFrom-Json
if ($paths.Count -ne 74 -or $record.files.Count -ne 74) { throw 'Inventory changed' }
if (@(Compare-Object $paths @($record.files.path)).Count) { throw 'Allowlist mismatch' }
foreach ($item in $record.files) {
    if ((Get-FileHash -LiteralPath $item.path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256) {
        throw 'Source changed since review; repeat verification'
    }
}
git add --dry-run -- $paths
# Inspect the exact list above; only after explicit authorization:
git add -- $paths
if ($LASTEXITCODE -ne 0) { throw 'Staging failed; inspect the index' }
git diff --cached --check
if ($LASTEXITCODE -ne 0) { throw 'Staged whitespace check failed' }
git diff --cached --stat
git diff --cached --name-status
git diff --cached
# Check exact approved staged paths, then execute only when separately authorized:
git commit -m "feat: add local API and PostgreSQL foundation"
```

If a wrong path was staged, use `git restore --staged -- <specific-path>` to
remove only that index entry while keeping work. Review before making any commit.
Do not use a reset/clean command to discard this uncommitted multi-checkpoint work.

After an authorized, inspected commit, and separate authorization to publish:

```powershell
if ((git branch --show-current) -ne 'feat/milestone-2-api-database') { throw 'Unexpected branch' }
if (@(git status --porcelain).Count) { throw 'Unreviewed working-tree changes' }
$origin = git remote get-url --push origin
if ($origin -notin @('https://github.com/AvaliVava/travel-concierge-ai.git', 'git@github.com:AvaliVava/travel-concierge-ai.git')) {
    throw 'Unexpected publication target; inspect privately'
}
git log -1 --oneline
git show --stat HEAD
git push --dry-run origin HEAD:refs/heads/feat/milestone-2-api-database
# Inspect remote state and only after explicit authorization:
git push --set-upstream origin HEAD:refs/heads/feat/milestone-2-api-database
# If GitHub CLI is already installed/authenticated and PR creation is authorized:
gh pr create --draft --repo AvaliVava/travel-concierge-ai --base main --head feat/milestone-2-api-database --title "Add local FastAPI and PostgreSQL persistence foundation" --body-file tmp/milestone-2f/PR_DESCRIPTION.md
```

Do not force-push. If remote main or the target branch has changed, stop and
review/reverify the difference; this task does not authorize a rebase or merge.
Hosted checks remain unverified and OPEN-17; a local draft is not merge approval.

## Rollback and recovery considerations

- This checkpoint changes no application/schema state and needs no database rollback.
  Keep the previous implementation and all allocation records/data/evidence intact.
- If later code must be reverted after a published commit, prepare a separately
  reviewed revert; do not rewrite shared history or assume a code revert reverses DB state.
- A database downgrade is destructive. Never downgrade development or an earlier
  review allocation. Only newly allocated, identity-verified disposable targets
  may be used for the approved data-loss demonstration.
- An unavailable engine, credential mismatch, failed allocation or changed marker
  requires inspection. Retain partial intent/data; do not delete/recreate volumes,
  rerun role initialization, broaden privileges or retry unknown writes automatically.
- Production backup/restore, release rollback, credential rotation and operational
  recovery are not established by these local tests and remain separately gated.

## Original readiness assessment (superseded by successful resumption)

**Prepared for independent review with explicit blockers; not ready to declare
Milestone 2 fully verified or to publish the PR.** Current offline, package,
source-scope and static evidence is recorded; the fresh live gate remains unmet,
and the new negative stale-lock check is inconclusive. No protected implementation,
accepted migration history, prior evidence or owner decision was changed to make
verification pass. Stop here for review, with no staging/commit/push/PR or Milestone 3.

## Reconciled readiness assessment

**The original Docker blocker is cleared, and the owner reports final 2F evidence
passed independent review.** The accepted outcome combines the earlier 194
offline passes, fresh 28-test PostgreSQL pass, preserved cluster/old data,
packaging verification and 74-file inventory. No unresolved blocking
implementation or fresh-live verification issue remains identified in that
evidence. P3's stale-lock negative checks stay inconclusive; the engineering
limitations above remain explicit.

This documentation reconciliation awaits owner review. No stage, commit, push,
merge, PR, deployment or Milestone 3 is authorized or performed. Production
readiness and deferred requirements are not implied.
