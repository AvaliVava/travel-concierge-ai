# Milestone 2D baseline: database contracts and migrations

Recorded: 2026-12-01. Status: **implemented and locally verified for D1-D5;
pending independent review**. The owner accepts 2A, 2B and 2C for progression.
This task authorizes only 2D; 2E remains pending. Codex supplied the bounded
implementation and verification. No production readiness is claimed.

Authority: the complete [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
[accepted ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md),
the [accepted Milestone 2 specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md),
and the owner's explicit 2D task. The [2B](MILESTONE_2B_BASELINE.md) and
[2C](MILESTONE_2C_BASELINE.md) logs remain byte-identical historical evidence.
Setup and command forms are in [local setup](../development/LOCAL_SETUP.md).

## Preflight and preserved baseline

- Branch: `feat/milestone-2-api-database`.
- HEAD: `1ebe7e308dc904bc8e32db06beb5db40b3e803cf`, unchanged.
- Initial status: 12 tracked modifications, 37 untracked paths; no staged files.
  All 157 Git-visible files were hashed before edits. The 53 repository files in
  the reviewed 2C ZIP matched current bytes; its SHA256 was
  `bb07be4e23940edca521339b979be7be82b56414a10796b687bab42dbe5b5dce`.
- Required documents were read completely before implementation. The 2C
  `preflight` and live `verify` succeeded, including all 23 validation groups.
- PostgreSQL: `18.7 (Debian 18.7-1.pgdg13+5)`, platform `linux/amd64`, image
  `postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`.
- Existing container: `travel-concierge-ai-local-postgres-1`, ID
  `a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b`;
  volume `travel-concierge-ai-local-pg18-data`; system identifier
  `7714354641624707115`; binding only `127.0.0.1:5432`.
- API is non-superuser/no CREATEDB/CREATEROLE/schema CREATE. Migration owns
  development, without CREATEDB/CREATEROLE. Allocator has CREATEDB without role
  memberships or development CONNECT. Development initially has no user tables.

## Implemented boundary

One model/table, `public.trip_drafts`, and Alembic's `public.alembic_version`:

| Column | Exact contract |
| --- | --- |
| `id` | UUID, NOT NULL, application UUID4, primary key `pk_trip_drafts`; no server UUID default/extension |
| `label` | VARCHAR(120), NOT NULL; `ck_trip_drafts_label_length`: `char_length(label) BETWEEN 1 AND 120` |
| `created_at` | TIMESTAMPTZ, NOT NULL, database default `CURRENT_TIMESTAMP` |

The primary key is the only application index. There are no additional fields,
business uniqueness rules or seeds. API/domain normalize labels and reject
non-string/blank/overlength values; database length enforcement intentionally
does not replace the domain whitespace rule. Request/response contracts are
unchanged. Responses serialize aware instants as UTC with `Z`; sessions set UTC.

The API owns one explicit synchronous write transaction, returning 201 only
after commit. Repositories flush/refresh and project frozen domain data without
committing; no ORM entity crosses HTTP. Request cleanup rolls back unfinished
work and closes sessions. Errors preserve the approved sanitized envelopes and
server-generated request IDs. Storage availability faults return 503; unmapped
integrity/persistence faults return 500. No automatic write retry is introduced;
connection loss at commit can leave an unknown outcome.

Only POST `/api/v1/trips` and GET `/api/v1/trips/{trip_id}` are added. POST sends
the exact relative Location header; bodies contain only id/label/created_at.
OpenAPI identifies a local synthetic demonstration without authentication or
ownership enforcement. CORS remains disabled. No customer/booking/provider or
financial domain is implemented.

Readiness uses its own bounded connection for SELECT 1, exact single revision,
column/type/default/constraint checks and runtime SELECT authority. It closes
the connection after all outcomes. It neither creates nor migrates schema.
Missing/incorrect/multiple revisions, unavailable resources, failed connection
or mismatched schema return 503. Liveness does not query PostgreSQL.

## Migration identity and access

Single initial revision: **`20261201_0001`**, parent `None`. The configuration,
environment, template and revision are installed resources. No hard-coded URL,
sys.path/PYTHONPATH mutation, startup migration or ORM create_all is used.
Offline heads/history/SQL need no credentials. Online operations require the
separate `MIGRATION_DATABASE_URL`, matching a recorded disposable target and
`tc_migration`; no API URL fallback. Raw online Alembic calls without the guarded
connection/allocation fail. The runner intentionally exposes no development
target, arbitrary revision/stamp or database deletion command.

All DDL is executed by `tc_migration`. Its initial revision grants `tc_api` only
public-schema USAGE, trip-draft SELECT/INSERT and version-table SELECT. No
UPDATE/DELETE/TRUNCATE, schema administration, role membership, database creation
or future-table/default grant is introduced. Both application table and version
metadata remain migration-owned.

### Exact disposable databases used

| Purpose | Database | OID | Allocation ID | Owner / migration identity |
| --- | --- | --- | --- | --- |
| Initial diagnostic upgrade; no downgrade | `travel_concierge_test_461f62ffb8d74871b577d9ea76e73b27` | 16394 | `5bfd1349277b40fbbbbd817dabe1a42f` | `tc_migration` |
| Complete accepted D2-D5 run | `travel_concierge_test_93fd2a43280e4d5d86b2a58a630c93f6` | 16411 | `3c33a507a0ea4d4fa9c4075ff25b2d9e` | `tc_migration` |

Each was created empty by `tc_test_allocator` after recording intent. Because the
allocator cannot SET ROLE to the migration owner, the existing bootstrap
superuser performed only the verified new database's access restriction,
server-side random marker and ownership handoff. No cluster memberships or
existing database/role settings changed. The migration owner verified the new
OID/owner/marker and restricted the new public schema before migration.

Private records/configuration are under ignored `tmp/milestone-2d/allocated/`
and `tmp/milestone-2d/verified/`, protected with the existing private ACL helper.
No passwords or raw URLs are recorded here. Every online migration rechecks the
exact database/current role/OID/owner/marker on its DDL connection. Prefix
matching alone never authorizes destructive work. Container/cluster identity
was checked before allocation and again at handoff. The local record is an
operational guard; host administrators/bootstrap access remain trusted.

### Actual upgrade/downgrade evidence

On OID 16411: initial public table list empty; upgrade creates exactly the two
expected tables at the supported head with the approved columns/constraints/
default. A committed synthetic row precedes downgrade. Downgrade leaves only an
empty version table at base; readiness is 503 and liveness 200. Re-upgrade
restores the correct empty draft table and supported version. Both drift checks
succeed. Downgrade's row loss is deliberate and irreversible; re-upgrade restores
schema, not data. No downgrade or other migration targeted `travel_concierge_dev`.

API connections on OID 16411 verified user/database, non-superuser/no CREATEDB/
CREATEROLE, no database/schema CREATE, exactly SELECT/INSERT application grants
and version SELECT. Actual CREATE DATABASE, CREATE SCHEMA, ALTER TABLE, DROP
TABLE, version UPDATE and draft DELETE each failed with SQLSTATE **42501**.

Actual in-process ASGI POST returned **201**, exact Location and normalized
synthetic response; GET returned **200**, identical fields. Readiness at the
correct head returned **200**, exact `{"status":"ready"}`; missing schema/base
returned **503**. Liveness returned **200** throughout. Request IDs parsed as
UUIDs. The final synthetic draft is retained for independent review. These
checks are D5 evidence, not the independent-connection/recreated-app proof in E3.

## Exact executed verification commands

Repository root unless an outside directory is explicitly selected:

```powershell
git branch --show-current
git rev-parse HEAD
git status --short --untracked-files=all
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py preflight
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py verify
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip install --python tmp/milestone-2b/editable/Scripts/python.exe --no-deps --no-build-isolation --offline --editable .
& .\tmp\milestone-2b\tools\Scripts\uv.exe lock --check --offline
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/allocate_test_database.py --directory tmp/milestone-2d/allocated
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration check --env-file tmp/milestone-2d/allocated/.env.allocated-postgres --allocation tmp/milestone-2d/allocated/allocation.json
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/allocate_test_database.py --directory tmp/milestone-2d/verified
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/integration/test_checkpoint_2d.py -q --tb=no --checkpoint-2d-allocation tmp/milestone-2d/verified/allocation.json --checkpoint-2d-env-file tmp/milestone-2d/verified/.env.allocated-postgres
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/unit tests/contract -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ozbxKZ/milestone-2d-offline-final' --junitxml tmp/milestone-2d/offline-tests.xml
$env:UV_CACHE_DIR = 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ozbxKZ/milestone-2d-uv-cache'
$env:UV_PYTHON_DOWNLOADS = 'never'
& .\tmp\milestone-2b\tools\Scripts\uv.exe build --wheel --offline --no-build-isolation --python tmp/milestone-2b/editable/Scripts/python.exe --out-dir tmp/milestone-2d/dist
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip install --python tmp/milestone-2b/wheel/Scripts/python.exe --no-deps --offline --reinstall tmp/milestone-2d/dist/travel_concierge_backend-0.1.0-py3-none-any.whl
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/editable/Scripts/python.exe
& .\tmp\milestone-2b\tools\Scripts\uv.exe pip check --python tmp/milestone-2b/wheel/Scripts/python.exe
```

The final build's verbose output was redirected to ignored
`tmp/milestone-2d/build-output.txt` and checked for a zero exit. Earlier build
used an in-checkout ignored uv cache and emitted a distribution-cache warning;
the final external-cache build avoids it. Payload checks confirm no cache files.
No new dependency versions were resolved/installed. Only this local project was
reinstalled in the existing isolated 2B editable/wheel environments; the owner's
original virtual environment was not modified. Python 3.11.9, uv 0.13.8,
setuptools 84.2.1 and the 34-distribution editable graph remain as in the 2B log;
`uv.lock` is byte-identical. Dependency checks pass for 34 editable and 24 wheel
distributions.

Outside-checkout commands (all absolute paths, isolated Python):

```powershell
Push-Location -LiteralPath 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ozbxKZ/milestone-2d-outside'
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2d/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --smoke
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/wheel/Scripts/python.exe' -I -B 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2d/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --require-wheel-install --smoke
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/wheel/Scripts/python.exe' -I -B -m travel_concierge_database.migration check --env-file 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2d/verified/.env.allocated-postgres' --allocation 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2d/verified/allocation.json'
Pop-Location
```

Both package gates pass: **29 imported modules**, zero import configuration
reads/database construction/network activity, **4 migration resources**, one
head and offline SQL rendering, startup/cleanup, liveness 200 and readiness 503
under synthetic unavailable configuration. Non-editable imports resolve inside
the wheel environment. The installed wheel also passes the real drift check on
OID 16411 from outside the checkout. Final wheel: **37 entries**, exactly four
approved roots plus metadata; SHA256
`2B61E789A6860BA25DB590A2C7466F2F2A9569AD6192719D1DC8735DE2648F58`.

### Results, failures and limits

- Final offline suite: **185 passed, 1 warning, 4.07s**, exit 0; the 132 existing
  2B/2C cases plus 53 focused 2D cases. No failures/skips. Default discovery stays
  offline; live fixtures are lazy and explicitly selected. No SQLite substitute.
- Live D2-D5 run: **3 passed, 1 warning, 1.73s**, exit 0. The shared fixture
  performs the bounded real migration round trip and records sanitized checks;
  the tests assert schema reversal, privileges and API/readiness respectively.
- The warning in both groups is the existing Starlette HTTPX deprecation. No
  HTTPX2 or unrelated library was introduced.
- Initial live run on OID 16394: **3 setup errors**, exit 1. Upgrade and a
  synthetic row committed, then Alembic incorrectly classified its own version
  table as removable because reflection normalizes public to the default schema.
  Diagnosis emitted only exception types/frames and safe schema metadata. The
  environment filter now excludes only Alembic's own version table in public/
  normalized-default schema, preserving application drift detection. The applied
  revision itself was not rewritten. A diagnostic retry correctly refused the
  now-nonempty database (3 setup errors, no further DDL). The corrected check
  passed there; a fresh second allocation supplied complete empty-upgrade evidence.
- Both disposable databases are retained. There is no automatic deletion or
  cleanup framework. Reusing their records for the empty-schema fixture fails;
  a fresh authorized run requires a fresh recorded allocation.
- E3's independent connection/app recreation, injected rollback/uncertain-commit
  scenarios, broad pool/outage faults and repeated isolated runs remain pending
  in 2E. This bounded 2D run must not be called the full Milestone 2 suite.
- Alembic autogeneration misses some constraint/security changes; explicit
  schema/grant assertions supplement it. Local guards/ACLs are not production
  security. There is no authentication, TLS, customer data or production sizing.

## Final static and preservation verification

Executed:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -I -B tmp/milestone-2d/audit_checkpoint.py
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

All exit **0**. The ignored audit compares the pre-2D hashes/review archive,
current inventory, criteria/open-decision text, installed versions, known current
credentials and before/after Docker/development identities. **137 of 157 original
Git-visible files are byte-identical**; only the 20 authorized existing paths
below differ. No original source or placeholder was deleted. All **26 acceptance
criteria**, the **2B-2F sequence**, and **17 OPEN rows** are unchanged, including
only the previously approved partial OPEN-14 decision. The Foundation
Specification remains byte-identical at SHA256
`587A67264E5DE587A2E74CD382101F68E15D4C400E70B49F9EAD0CD879EC1AC6`.

The existing container/volume/network/image configuration and unrelated container
identities/states/mounts/ports match the pre-task snapshot. The owned cluster's
system identifier and all 23 original 2C SQL verification groups still match.
Development OID/owner/access ACL and empty user schema are unchanged; actual
development liveness is 200 and readiness 503. Both allocated test databases are
at the expected revision, with migration-owned tables and one retained synthetic
row each. There was no service stop/restart or Docker-resource mutation.

Foundation validator: **PASS**, exit 0; **143 blueprint directories**, **9 required
documents**, **411 local Markdown links**, **25 ignore protections**, empty example
values, **176 Git-visible files**, six limited credential-pattern groups.
The known four generated credential values occur in zero Git-visible files;
private target files are ignored. This is scoped detection, not a security audit.
`git diff --check` is clean; untracked/modified files also pass explicit trailing
whitespace/conflict-marker checks. Final expanded Git status has **12 tracked
modifications, 56 untracked paths, no staged paths or deletions** (68 combined
2B-2D paths, not 68 new files). The complete task-relative inventory is below.

| Criterion | Evidence and acceptance assessment |
| --- | --- |
| D1 | Met locally: one `20261201_0001` head; 4 installed assets, offline SQL and protected target checks; editable/wheel resources resolve outside checkout |
| D2 | Met locally: real upgrade from empty allocated OID 16411 creates exact proposed table/defaults/constraints and correct head |
| D3 | Met locally: committed synthetic row lost at downgrade/base; table absent; re-upgrade empty and drift checks pass |
| D4 | Met locally: API uses explicit DML/metadata grants, six actual SQLSTATE 42501 denials, migration-owned objects and no runtime migration |
| D5 | Met locally: real POST 201/Location and GET 200 identical synthetic fields; readiness 200 only at verified schema/head |

These assessments await independent review; they neither complete 2E/2F nor
authorize production use.

## Complete task-relative file inventory

Relative to the 157-file pre-2D source snapshot: **20 modified, 19 created,
0 deleted**. These include existing untracked 2B/2C files; they are not 39 new
Git-tracked files. Prior checkpoint logs, the Foundation Specification, lock,
2C helper/target guards and Docker/init configuration remain unchanged.

| Task action | File |
| --- | --- |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/README.md](../../automation/README.md) |
| Modified | [automation/validation/verify_python_package.py](../../automation/validation/verify_python_package.py) |
| Modified | [database/session.py](../../database/session.py) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/decisions/ADR-0002-python-api-database-conventions.md](../decisions/ADR-0002-python-api-database-conventions.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../development/LOCAL_SETUP.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../limitations/KNOWN_LIMITATIONS.md) |
| Modified | [docs/product-requirements/PROBLEM_STATEMENT.md](../product-requirements/PROBLEM_STATEMENT.md) |
| Modified | [packages/shared/schemas/trips.py](../../packages/shared/schemas/trips.py) |
| Modified | [pyproject.toml](../../pyproject.toml) |
| Modified | [services/api/app/api/dependencies.py](../../services/api/app/api/dependencies.py) |
| Modified | [services/api/app/api/health.py](../../services/api/app/api/health.py) |
| Modified | [services/api/app/main.py](../../services/api/app/main.py) |
| Modified | [services/api/app/middleware/errors.py](../../services/api/app/middleware/errors.py) |
| Modified | [specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md) |
| Modified | [tests/conftest.py](../../tests/conftest.py) |
| Modified | [tests/contract/test_api.py](../../tests/contract/test_api.py) |
| Created | [automation/scripts/allocate_test_database.py](../../automation/scripts/allocate_test_database.py) |
| Created | [database/migration.py](../../database/migration.py) |
| Created | [database/migrations/alembic.ini](../../database/migrations/alembic.ini) |
| Created | [database/migrations/env.py](../../database/migrations/env.py) |
| Created | [database/migrations/script.py.mako](../../database/migrations/script.py.mako) |
| Created | [database/migrations/versions/20261201_0001_trip_drafts.py](../../database/migrations/versions/20261201_0001_trip_drafts.py) |
| Created | [database/models/__init__.py](../../database/models/__init__.py) |
| Created | [database/models/trips.py](../../database/models/trips.py) |
| Created | [database/readiness.py](../../database/readiness.py) |
| Created | [database/repositories/__init__.py](../../database/repositories/__init__.py) |
| Created | [database/repositories/trips.py](../../database/repositories/trips.py) |
| Created | [docs/engineering-log/MILESTONE_2D_BASELINE.md](MILESTONE_2D_BASELINE.md) |
| Created | [packages/domain/trips/__init__.py](../../packages/domain/trips/__init__.py) |
| Created | [services/api/app/api/v1/__init__.py](../../services/api/app/api/v1/__init__.py) |
| Created | [services/api/app/api/v1/trips.py](../../services/api/app/api/v1/trips.py) |
| Created | [tests/contract/test_trips.py](../../tests/contract/test_trips.py) |
| Created | [tests/integration/conftest.py](../../tests/integration/conftest.py) |
| Created | [tests/integration/test_checkpoint_2d.py](../../tests/integration/test_checkpoint_2d.py) |
| Created | [tests/unit/test_database_contracts.py](../../tests/unit/test_database_contracts.py) |

Ignored local artifacts include allocation records/private environment files,
sanitized SQL/audit reports, test XML, wheel/build outputs and cache/temp files.
Only two newly allocated test databases were added inside the existing cluster.
No container/volume/network/image was created, removed, stopped or restarted.
No paid/provider/cloud/production or financial service was contacted. No branch
change, commit, push, merge or PR occurred. Stop for independent review; 2E is
not authorized by this evidence.
