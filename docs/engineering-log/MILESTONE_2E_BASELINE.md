# Milestone 2E baseline: testing and failure cases

Recorded: 2026-12-02. Status: **implemented; E1-E8 locally verified, pending
independent review**. No production-ready capability is claimed.
The owner states 2D passed independent review and authorizes only 2E. Checkpoint
2F, production and financial operations remain gated. Authority is the complete
[Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
[ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md), the accepted
[Milestone 2 specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md),
and the owner's 2E task. Prior evidence remains in the unchanged
[2B](MILESTONE_2B_BASELINE.md), [2C](MILESTONE_2C_BASELINE.md), and
[2D](MILESTONE_2D_BASELINE.md) logs.

## Defect recorded before correction

The first real PostgreSQL diagnostic suite returned **27 passed, 1 failed**.
Failing test:
`tests/integration/test_checkpoint_2e.py::test_e6_missing_schema_readiness_and_data_contract`.
It expected the approved `503 database_unavailable` envelope when the required
draft table is absent; the existing implementation returned **500 internal_error**.
Readiness correctly returned 503 and liveness remained 200. The controlled fault
was on newly allocated migration database OID 16439, never development or either
retained 2D database.

Root cause: PostgreSQL undefined-table SQLSTATE **42P01** is wrapped as SQLAlchemy
`ProgrammingError`. The generic database error handler recognizes operational,
interface and pool errors, but treats this known backing-schema unavailability
as an unmapped internal persistence failure. Section 4's availability contract
and section 7's backing-resource fault checks require a sanitized 503 here.
Unmapped programming/integrity failures must retain 500 behavior.

Affected application source: [errors.py](../../services/api/app/middleware/errors.py).
Planned minimum correction: classify only DBAPI SQLSTATE 42P01 as backing-schema
unavailability, preserving the generic error text, request ID, no-retry policy
and all other exception mappings. No migration revision, schema, endpoint or
architectural change is needed. Add an offline regression for the narrow mapping,
then run both complete suites on fresh allocations. This diagnosis was written
before editing that application handler; final correction/results follow below.

The first offline run returned 190 passed/1 failure because the collection guard
blocked Python's Windows platform.machine()/cmd/ver probe during SQLAlchemy import.
The test harness now caches that standard-library platform probe before guarding
collection; its six focused offline cases pass. No application behavior was
changed for that harness issue.

## Completed correction and preflight

The handler was corrected exactly as scoped above: SQLSTATE 42P01 now returns
503 `database_unavailable`; other programming/integrity faults remain 500.
The narrow offline regression covers both 42P01 and syntax-error 42601. The
unchanged live missing-schema test passes in both final runs. No accepted
migration, metadata, endpoint, request/response schema, packaging convention or
architectural boundary was changed.

- Branch: `feat/milestone-2-api-database`.
- HEAD: `1ebe7e308dc904bc8e32db06beb5db40b3e803cf`, unchanged.
- Initial status: 12 tracked modifications, 56 untracked paths, nothing staged.
- Reviewed 2D ZIP SHA256:
  `e7fa0aa785d915e3381a51804bad5d1dae7e774518f1faf016d69d377deec6ca`.
  Its 72 repository files match current source at preflight. All 176 Git-visible
  files were verified against the review archive/pre-2D snapshot and hashed before
  edits. The complete required documents were read before implementation.
- The existing 2C preflight and all 23 SQL verification groups passed. PostgreSQL
  is 18.7 on `linux/amd64`, pinned image
  `postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`.
- Container ID remains
  `a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b`;
  container `travel-concierge-ai-local-postgres-1`, volume
  `travel-concierge-ai-local-pg18-data`, system identifier `7714354641624707115`,
  IPv4 binding only `127.0.0.1:5432`. No resource was restarted/replaced.
- Existing 2D OIDs **16394** and **16411** have their expected owner, revision and
  one synthetic row each. Row-content hashes and all existing allocation/evidence
  file hashes were saved for final preservation checks. Development remains empty
  and unmigrated; no test writes target it.

## Test isolation and retained allocations

The unchanged allocator records intent before CREATE DATABASE, verifies the new
OID and transfers only that database to `tc_migration` through the existing
bounded bootstrap handoff. No cluster role/membership changes are introduced.
The runner validates the verified preflight record before allocation. Each test
harness checks cluster/container identity, exact database/owner/OID/marker and
separate runtime/migration targets before live work. Every target is PostgreSQL;
there is no SQLite or mock replacement for live evidence.

Each complete run allocates separate application, migration and regression
databases. Ordinary API tests bind request sessions to an outer transaction with
`join_transaction_mode="create_savepoint"`, then roll it back. E3 and injected
rollback cases use normal committed request sessions, independent engines and
application recreation instead. No concurrent requests use the shared savepoint
connection. All database cases execute sequentially.

Test-only cleanup verifies the exact new allocation on its DELETE transaction and
removes only registered synthetic UUIDs. In 2E context, the unchanged 2D regression
module's new row is removed from its fresh regression allocation after its test;
the original 2D allocations and evidence are never selected or modified.
At every function boundary there are zero application rows, API connections and
idle-in-transaction connections. Module-scoped regression fixture connections are
not misreported as leaks; after the suite all target connections are zero.

All allocations below remain, owned by **tc_migration**, in the same verified
cluster. No database, container or volume was deleted. Diagnostic targets are also
retained, at the supported head with zero rows after the controlled diagnostics.

| Run / purpose | Database | OID | Allocation ID |
| --- | --- | --- | --- |
| Diagnostic / application | `travel_concierge_test_386914d24a614fdfbde35c4bc66618be` | 16438 | `26a30bfc4a174de580be3ec88c609832` |
| Diagnostic / migration | `travel_concierge_test_7219fed1fb884528ae401ebcf1d35c81` | 16439 | `87596286fbc94ae295ec581d549346bb` |
| Diagnostic / regression | `travel_concierge_test_6c0ca0e5d0bf4261a1f928715a23d4bf` | 16440 | `72c15d47886a4796b98f513dc39dcb53` |
| Run 1 / application | `travel_concierge_test_2a4a1dcd8a58435cb7f0b60f2c543e4b` | 16529 | `ac7003bb15b541f1b18f4435181031be` |
| Run 1 / migration | `travel_concierge_test_e334c1ef16c0415f895359f3d235a4a0` | 16530 | `a14e32c08351408a9dbc4500db251b13` |
| Run 1 / regression | `travel_concierge_test_65dbae954b814a62a0f47d7a07232069` | 16531 | `5ef28d0c66064893919530f83f0e3334` |
| Run 2 / application | `travel_concierge_test_c5883e37d4d5486a9cf269f93c816ee0` | 16610 | `e1e03474fcca46f4b38036d09be1ec07` |
| Run 2 / migration | `travel_concierge_test_f37d6d0070f3413b9d6cd1c3ba76c17e` | 16611 | `8e8dcdfbb0da435ca778c686484c54da` |
| Run 2 / regression | `travel_concierge_test_d6f6406b748b4c6c97a82c8d64d975a6` | 16612 | `a097e5bb45dd4d998c0ceb35e3def2d3` |

## E1-E8 evidence

| Criterion | Observed result |
| --- | --- |
| E1 | Existing validation/domain/error/OpenAPI/request-ID regressions pass; new repository spies prove flush/refresh, frozen data projection and no repository commit. Domain imports have no HTTP/ORM dependency. Protected live collection reads no private configuration and starts no application process/network work. Explicit missing-target live invocation fails rather than skips. |
| E2 | Offline ASGI response-start observer sees 201 only after commit-completed. After-flush and commit exceptions produce errors, one repository call, rollback/close and no automatic write retry. Uncertain commit does not imply no write. |
| E3 | Real POST 201 is visible through a separate engine/backend PID before first-app disposal. First app/resources are disposed; a different app/engine GET returns identical persisted fields. No savepoint override. |
| E4 | Eight invalid body variants write no rows; missing UUID gives 404; malformed UUID/JSON and unexpected fields give sanitized 422. SQL-like text is literal, duplicate labels have distinct UUIDs, and 120 Unicode codepoints succeed. Ordinary writes remain inside the rolled-back outer transaction. |
| E5 | Test-only exception after the real repository flush/refresh yields sanitized 500, no row on an independent connection, and next POST 201 succeeds. Direct PostgreSQL null/empty/overlength writes return 23502/23514/22001; rollback restores the same session for SELECT 1. |
| E6 | Missing schema, empty/old/unsupported/multiple revisions, rejected credentials, exhausted pool and actual statement cancellation yield readiness 503; liveness stays 200. Missing-schema/unavailable/pool/timeout data operations return sanitized 503. Revision/schema faults are restored only on fresh test targets. |
| E7 | Exclusively bound, nonlistening loopback targets refuse connection without stopping PostgreSQL. Readiness 503 occurs in 2.0043s and 1.9967s, each below the specified five-second allowance with a two-second connect limit. No production latency claim. |
| E8 | Two fresh complete suites pass 28 tests each; second order is exact reverse. All 56 function-boundary isolation checks pass. Each final run ends with zero rows and zero connections across its three databases. No original 2D state changes. |

E3 backend evidence: run 1 request PID **42025**, independent PID **42026**;
run 2 request PID **42508**, independent PID **42509**. These are observed process
identifiers at verification time, not durable database identities.

Pool tests use size 1, no overflow and a one-second wait; readiness fails after
**1.0122s** / **1.0204s**, then returns 200 after releasing the held connection.
Real statement timeout is **50ms**, with a test-only event replacing selected
queries by a 250ms sleep. Readiness, POST and GET each produce PostgreSQL SQLSTATE
**57014** and sanitized 503; removing the event restores readiness 200 and zero
checked-out connections. The event is never installed in application code.

Dedicated migration targets and the unchanged 2D regression suite verify upgrade,
synthetic row, downgrade/base/table absence, re-upgrade/empty and drift checks in
both orders. Only fresh test version metadata is altered for negative tests;
the approved revision `20261201_0001` and all migration files remain byte-identical.

## Exact commands and results

From the repository root:

```powershell
git branch --show-current
git rev-parse HEAD
git status --short --untracked-files=all
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py preflight
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py verify
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/unit tests/contract -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-9FKOSN/milestone-2e-offline-verified' --junitxml tmp/milestone-2e/offline-tests.xml
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/diagnostic --order normal
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/run-1 --order normal
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/run-2 --order reverse
```

- Final offline: **194 passed, 1 warning in 7.23s**, exit 0. This includes all
  185 previous cases, seven new E1/E2/collection cases and two error-map regressions.
- Diagnostic live: **27 passed, 1 failed, 1 warning in 15.05s**, exit 1; the
  missing-schema failure is documented above before its correction.
- Run 1: **28 passed, 1 warning in 14.48s**, exit 0; run ID
  `f452972698a84083b4fc6e760098d01b`, normal collected order.
- Run 2: **28 passed, 1 warning in 16.52s**, exit 0; run ID
  `be26a39ae1a9492192a7f411275c5b90`, exact reverse order on fresh allocations.
- Each complete live run includes all 24 E3-E7 integration cases, the separate
  migration round trip and three unchanged 2D regressions. Four tests carry the
  migration marker (a subset of the 28, not four additional executions).
- The persistent warning is the existing Starlette HTTPX deprecation; it remains
  visible. No HTTPX2 or other new dependency was added.

Normal order: 2D migration/privilege/API regressions; E3 commit; E4 invalid bodies,
missing/path/JSON/literal/duplicate/Unicode; E5 injected rollback and three SQL
constraints; E6 schema/revision/credentials/pool/statement faults; E7 refusal;
separate migration round trip. Run 2 reverses every node, including parameter
order. Exact 28-node lists are retained in each run's `test-order.json` and
`summary.json`; individual setup/call/teardown outcomes are in `test-results.jsonl`.
The runner creates no database on collection alone and records sanitized outputs.

The final negative-target test initially misclassified the fixture's sentence
"no database tests skipped" as a skipped-test result (193 passed/1 failed).
Its assertion now checks a numeric pytest skipped count, not that diagnostic word.
The corrected full offline result is 194/0. This is a test-harness correction,
not another application defect. Earlier focused transaction-order checks passed
six tests; the first complete post-handler-correction offline run passed 193
before the negative-target case was added.

### Lock and installed-package checks

```powershell
$env:UV_CACHE_DIR = 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-9FKOSN/milestone-2e-uv-cache'
$env:UV_PYTHON_DOWNLOADS = 'never'
& .\tmp\milestone-2b\tools\Scripts\uv.exe lock --check --offline
& .\tmp\milestone-2b\tools\Scripts\uv.exe build --wheel --offline --no-build-isolation --python tmp/milestone-2b/editable/Scripts/python.exe --out-dir tmp/milestone-2e/dist
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip install --python tmp/milestone-2b/wheel/Scripts/python.exe --no-deps --offline --reinstall tmp/milestone-2e/dist/travel_concierge_backend-0.1.0-py3-none-any.whl
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/editable/Scripts/python.exe
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/wheel/Scripts/python.exe
```

All exit 0. Build output was redirected to ignored `tmp/milestone-2e/build-output.txt`
and its exit checked. Python **3.11.9**, uv **0.13.8**, setuptools **84.2.1** and
the existing dependency versions are unchanged. Lock check resolves the same
34 distributions without changing `uv.lock`; dependency checks pass for 34
editable/24 wheel distributions. Only the local project wheel was reinstalled
in the isolated wheel environment. No dependency or owner-environment install.

Outside the checkout, using absolute paths and isolated Python:

```powershell
Push-Location -LiteralPath 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-9FKOSN/milestone-2e-outside'
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2e/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --smoke
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/wheel/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2e/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --require-wheel-install --smoke
Pop-Location
```

Both pass with **29 imported modules**, **4 migration resources**, one head,
offline SQL, startup/cleanup, liveness 200 and fail-closed readiness 503 under
unavailable synthetic settings. Import checks observe zero configuration reads,
database construction and network work. Wheel imports resolve in its own
site-packages; no test/cache/private artifact is packaged. Final wheel has
**37 entries**, SHA256
`4CAB71A70AD6C726A2C456C02C470F3B8A3A780879C2C3AFA94866409A954E24`.

## Final preservation and foundation verification

Executed from the repository root:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -I -B tmp/milestone-2e/audit_checkpoint.py
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

All exit **0**. The audit compares source/review hashes, inventory, approved
criteria/OPEN rows, exact installed versions, before/after container/volume/network
metadata, role/development state, both original 2D row hashes and their eight
private evidence files. It independently checks every retained 2E allocation's
OID/owner/marker/head, zero rows and zero final connections. It verifies the two
successful node lists are exact reverses and their 56 boundary records exist.

- **163 of 176 original Git-visible files remain byte-identical**; exactly the
  13 existing paths below changed and five were created. No source was deleted.
  The sole runtime change is the documented error-handler correction.
- All approved migration assets, project metadata, lock, allocation/2C tools,
  Docker/init configuration and 2B-2D baseline logs are byte-identical.
- All **26 acceptance criteria**, the **2B-2F sequence**, and all **17 OPEN rows**
  retain their original wording. OPEN-14 remains partially decided only in the
  previously approved Python scope. Foundation SHA256 remains
  `587A67264E5DE587A2E74CD382101F68E15D4C400E70B49F9EAD0CD879EC1AC6`.
- Existing container ID/configuration, named-volume identity/labels, networks,
  unrelated containers, development OID/owner/ACL/empty schema and original 2D
  OIDs 16394/16411 with unchanged row hashes all match preflight. All 23 original
  2C verification groups pass. No Docker resource was restarted/replaced/deleted.
  New test databases intentionally add data within the existing owned volume;
  existing database/schema/row evidence is preserved.
- All nine new 2E allocations remain at `20261201_0001`, zero rows and zero
  connections. No cleanup operation deleted a database. Both old 2D rows remain.
- Foundation validator **PASS**: **143 blueprint directories**, **9 required
  documents**, **447 Markdown links**, **25 ignore protections**, empty example
  values, and **181 Git-visible files** scanned against six credential patterns.
  Current four credential values occur in zero Git-visible files; selected
  sanitized evidence contains no such value or full database URL. Private target
  environment files remain ignored. This is limited detection, not a security audit.
- `git diff --check` is clean. Explicit checks also cover whitespace/conflict
  markers in new files. Expanded status: **12 tracked modifications, 61 untracked
  paths, no staged paths or deletions** (73 combined checkpoint paths).
- The wheel's packaged handler bytes match final source and its recorded SHA256.
  No unapproved import root, library or application feature was added.

Sanitized preservation results are retained at `tmp/milestone-2e/audit-results.json`.
Tests and role checks use only the owned local PostgreSQL service. No paid API,
supplier, AWS, production or financial operation occurred.

## Complete task-relative source inventory

**13 existing files modified, 5 created, 0 deleted** relative to the pre-2E
176-file snapshot. Prior 2B-2D logs and their private evidence are preserved.
The only runtime behavior edit is the narrow error mapping. The test fixture and
runner changes add verification/isolated synthetic-row cleanup, not product features.

| Task action | File |
| --- | --- |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/README.md](../../automation/README.md) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/decisions/ADR-0002-python-api-database-conventions.md](../decisions/ADR-0002-python-api-database-conventions.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../development/LOCAL_SETUP.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../limitations/KNOWN_LIMITATIONS.md) |
| Modified | [docs/product-requirements/PROBLEM_STATEMENT.md](../product-requirements/PROBLEM_STATEMENT.md) |
| Modified | [services/api/app/middleware/errors.py](../../services/api/app/middleware/errors.py) |
| Modified | [specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md) |
| Modified | [tests/contract/test_trips.py](../../tests/contract/test_trips.py) |
| Modified | [tests/integration/conftest.py](../../tests/integration/conftest.py) |
| Created | [automation/validation/run_postgres_tests.py](../../automation/validation/run_postgres_tests.py) |
| Created | [docs/engineering-log/MILESTONE_2E_BASELINE.md](MILESTONE_2E_BASELINE.md) |
| Created | [tests/integration/test_checkpoint_2e.py](../../tests/integration/test_checkpoint_2e.py) |
| Created | [tests/integration/test_checkpoint_2e_migrations.py](../../tests/integration/test_checkpoint_2e_migrations.py) |
| Created | [tests/unit/test_transaction_order.py](../../tests/unit/test_transaction_order.py) |

Ignored local evidence includes source/database preservation snapshots, private
allocation manifests/configuration, sanitized per-test/acceptance/summary JSON,
test order, console output, offline XML, wheel/build/cache and temporary outputs.
These are not additional Git-visible source changes. No secrets are recorded here.

## Remaining limits and acceptance recommendation

Recommend acceptance of **2E for independent review** based on E1-E8 evidence.
2F has not begun. Nothing is committed, pushed, merged or deployed. The original
Foundation Specification/26 criteria/sequence/17 OPEN rows remain authoritative;
OPEN-14 retains only its existing approved Python API/database portion.

Limitations: this is Windows/Python 3.11/PostgreSQL 18.7 local evidence, not a
platform/load/security/production certification. The runner depends on the
verified local preflight record and existing private 2C configuration, not a
portable service bootstrap. CREATEDB remains cluster-wide; host administrators
and bootstrap access are trusted. No TLS, authentication or production sizing
is established. The five-second controlled refusal bound is not an SLO.
Commit-loss uncertainty is handled without automatic retry; no distributed
transaction/reconciliation guarantee is claimed. Databases are retained and
consume local storage; automatic database deletion is intentionally absent.
The existing HTTPX deprecation warning and Alembic detection limits remain.
No supplier, payment, booking, agent, cloud or other excluded feature was added.
