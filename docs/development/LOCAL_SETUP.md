# Local setup

Authority: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[accepted ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md), and
the [accepted Milestone 2 specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md).
The owner approved the Python API/database direction on 2026-11-10. Milestone 2
merged via PR #2; its historical commands/evidence below are not permission to
run database operations during 3C. The current task authorizes static frontend
foundation, inert security packaging, bounded installs and offline checks only.
Use [frontend setup](FRONTEND_SETUP.md) for current reproducible 3C commands and
[ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md) for
the approved local direction. The
[2E baseline](../engineering-log/MILESTONE_2E_BASELINE.md) records exact targets,
commands and evidence. Earlier logs remain historical and unchanged.

## Checkout and prerequisites

Use Windows PowerShell and Python 3.11. The verified interpreter is Python
3.11.9; uv is pinned to 0.13.8. Exact resolved versions and evidence are in the
[2B baseline](../engineering-log/MILESTONE_2B_BASELINE.md). No Node.js or Docker
service is required for the Python offline checks. Frontend conventions are
accepted only for local Milestone 3; worker/other packaging keeps OPEN-14 open.

```powershell
Set-Location 'C:\Users\VaVa\Desktop\travel-concierge-ai'
git branch --show-current
git status --short --untracked-files=all
```

The current Milestone 3C branch is `feat/milestone-3-frontend-identity`.
Historical Milestone 2 work used `feat/milestone-2-api-database`.
Do not switch branches during the current task.
Read the complete foundation and applicable decisions before changes. Historical
foundation tools, checkout paths and branch evidence remain in the
[foundation baseline](../engineering-log/FOUNDATION_BASELINE.md).

## Isolated tools and editable installation

Do not replace or install into an existing virtual environment. The commands
below create ignored checkpoint-specific environments and require the tools
directory to be absent. If it already exists, inspect and reuse the known
checkpoint environment rather than overwrite it. Dependency installation is
authorized for 2B; it requires package-index access and may download packages.

```powershell
if (Test-Path -LiteralPath 'tmp/milestone-2b/tools') {
    throw 'Inspect the existing checkpoint tools environment before proceeding.'
}
& .\.venv\Scripts\python.exe -m venv tmp/milestone-2b/tools
& .\tmp\milestone-2b\tools\Scripts\python.exe -m pip install uv==0.13.8
$uvExecutable = Join-Path (Get-Location).Path 'tmp\milestone-2b\tools\Scripts\uv.exe'
$env:UV_PROJECT_ENVIRONMENT = Join-Path (Get-Location).Path 'tmp\milestone-2b\editable'
$env:UV_PYTHON_DOWNLOADS = 'never'
& $uvExecutable sync --locked --python '.venv/Scripts/python.exe'
& $uvExecutable pip check --python '.\tmp\milestone-2b\editable\Scripts\python.exe'
& $uvExecutable run --locked pytest -q
```

The committed lock includes runtime and development dependencies. Locked sync
fails on stale metadata instead of silently replacing the lock. A dependency
change requires review, an explicit lock update and rerun checks. The default
pytest temporary directory must be outside the checkout: an installation test
uses isolated Python there to exclude checkout/PYTHONPATH import shortcuts.
The offline suite creates synthetic local configuration and prohibits application
network connections. It needs neither credentials nor PostgreSQL.

## Wheel and independent imports

Build with the same pinned uv executable and installed interpreter:

```powershell
& $uvExecutable build --wheel --out-dir tmp/milestone-2b/dist
& $uvExecutable export --locked --no-dev --no-emit-project --format requirements-txt --output-file tmp/milestone-2b/runtime-requirements.txt
```

Create a separate, previously absent wheel environment using Python's `venv`;
sync that requirements export with `uv pip sync --python <wheel-python>` and
install the built wheel using `uv pip install --python <wheel-python> --no-deps
<wheel-path>`. Do not use the owner's environment. From an existing directory
outside the checkout run both installed interpreters with absolute paths:

```text
<editable-python> -I <checkout>/automation/validation/verify_python_package.py --wheel <wheel-path> --smoke
<wheel-python> -I <checkout>/automation/validation/verify_python_package.py --wheel <wheel-path> --require-wheel-install --smoke
```

The [package verifier](../../automation/validation/verify_python_package.py)
currently checks five approved import roots, wheel payload, inert imports, lifespan,
liveness and default readiness without opening an application network connection.
The historical Milestone 2 verifier covered four roots; 3C adds the inert security
package root. It uses only installed runtime dependencies. Historical executed
paths/commands and results are in the 2B baseline. The verifier also checks the four actual 2D
migration assets and single head, including offline SQL from the installed package.

## Explicit local configuration and optional server

[.env.example](../../.env.example) contains empty placeholders only. Nothing
automatically discovers a local environment file. Settings can be supplied
directly to the factory, through process variables, or via an explicitly selected
ignored file passed as `create_app(env_file=Path(...))`; process variables win.
Do not overwrite an existing local file. A copied example is incomplete until
`APP_ENV` and `DATABASE_URL` are supplied.

`APP_ENV` permits `local` or `test` and defaults to `local` when omitted.
`DATABASE_URL` is required and secret: use the explicit `postgresql+psycopg`
dialect with a loopback host, database, username and password, without query
overrides. Never paste real credentials into commands, reports or logs. The
2B tests generate disposable synthetic DSNs; no database server is contacted.
Pool defaults are size 2, overflow 0, wait 1 second, driver connect timeout
2 seconds and server statement timeout 1000 ms. These are local controls,
not production sizing. Invalid settings stop application construction safely.

With valid settings already supplied, an optional local server command is:

```powershell
& $uvExecutable run --locked uvicorn travel_concierge_api.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

This command is guidance; verification uses in-process ASGI requests, without a
listening server. Access logging is disabled to avoid raw request paths/queries
in Uvicorn logs. The application logs only generated request identifiers,
route templates, method, status, duration and sanitized categories. Liveness is
`GET /health/live` with `200 {"status":"ok"}` after startup. Default readiness
was always `503` in 2B. In 2D, a fresh connection must validate SQL connectivity,
the exact installed head, expected table/columns/default/constraints and runtime
read access. Missing or invalid backing state returns 503. Liveness remains
independent. Development is unmigrated and still returns 503; only allocated
test targets have been migrated. The only data routes are synthetic draft POST/GET.

## Static verification and later gates

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

The foundation validator checks the blueprint, documentation links, empty example
values, ignore rules and common credential patterns. A clean scan is limited
evidence, not a security guarantee. Application tests and installed-package gates
are separate checks. Review both tracked diffs and nonignored new files.

Checkpoint 2B introduces no database service. The separately authorized 2C setup
below adds local PostgreSQL and role/connectivity verification. The 2D section
adds bounded schema/readiness/persistence checks. The 2E section records real
commit, transaction-failure and repeated integration evidence; overall review
remains 2F. Production and financial operations require explicit approval.

## Checkpoint 2C: local PostgreSQL only

Prerequisites: Docker Desktop running its Linux engine, the existing installed
Python 3.11 backend environment, Git and an unused IPv4 loopback port. The verified
context is `desktop-linux`, engine 29.9.3, Compose 5.7.0, Linux `x86_64` on Windows.
The utility rejects remote contexts and other platforms. Starting Desktop does
not configure PostgreSQL; inventory existing containers/volumes before proceeding.
Do not switch engines, change global Docker settings or take over another project.

[compose.postgres.yaml](../../infrastructure/docker/compose.postgres.yaml) uses the
official **PostgreSQL 18.7, Debian trixie, linux/amd64** image pinned to platform
digest `sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`.
The verified tag is `postgres:18.7-trixie`. This retains the approved major and
matches the observed engine; no production image/runtime choice is established.
The [official image documentation](https://hub.docker.com/_/postgres) requires
the PostgreSQL 18 named volume at `/var/lib/postgresql`, with this cluster in
`/var/lib/postgresql/18/docker`. Do not reuse an older-major data directory.

Project: `travel-concierge-ai-local`; service: `postgres`; container:
`travel-concierge-ai-local-postgres-1`; external named volume:
`travel-concierge-ai-local-pg18-data`. Only `127.0.0.1:<chosen-port>` publishes
container TCP 5432. No IPv6 wildcard or all-interface binding is allowed.
Restart policy is `no`, so initialization failures remain visible.

### Non-destructive preflight and unique credentials

The [utility](../../automation/scripts/local_postgres.py) creates credentials only
when its own files, project containers and named volume are absent. For a fresh
allocation, from the repository root:

```powershell
docker context show
docker info --format 'OSType={{.OSType}} Architecture={{.Architecture}}'
docker ps --all
docker volume ls
$localPython = Join-Path (Get-Location).Path 'tmp\milestone-2b\editable\Scripts\python.exe'
& $localPython -B automation/scripts/local_postgres.py init --port 5432
& $localPython -B automation/scripts/local_postgres.py preflight
& $localPython -B automation/scripts/local_postgres.py start
& $localPython -B automation/scripts/local_postgres.py verify
```

If 5432 is occupied or reserved, choose another unused port at `init`; never stop
the conflicting listener. Initialization refuses to overwrite an existing volume
or credential set. The helper probes exclusive loopback binding, renders and
validates Compose, checks Docker identity and verifies allocation labels before
container use. `start` creates only a previously absent, explicitly labeled volume
and uses `--no-recreate`; it never removes containers or volumes. If a later
check fails, stop and inspect the exact owned resource rather than recreating it.

Four random, separate passwords are written under ignored
`infrastructure/docker/.secrets/local-postgres/`; the ignored
`infrastructure/docker/.env.local-postgres` holds the port, allocation identity
and three purpose-specific URLs. Git ignore protection is checked before writing.
Windows ACLs restrict the directory/configuration to the current user, SYSTEM
and Administrators; Linux permissions use private modes. Local administrators,
Docker access and the Desktop/WSL VM remain trusted. Compose mounts password files
as read-only secrets; passwords are absent from Compose command arguments and its
rendered service environment. These are local file-backed secrets, not a cloud
secret service or protection from the host administrator.

The empty [.env.example](../../.env.example) lists configuration names only.
Do not fill tracked examples, print the ignored file, dump Compose's interpolation
environment, or paste URLs into commands/reports. No provider keys are needed.
The API still reads no environment file automatically: explicitly select the
ignored file with the existing factory interface if manually starting it.

### Role responsibilities and target guards

| Credential / variable | Local responsibility and limit |
| --- | --- |
| `tc_api` / `DATABASE_URL` | Connect to `travel_concierge_dev`, public-schema USAGE only; no superuser, CREATEDB, CREATEROLE, schema creation, temporary-table authority or role memberships |
| `tc_migration` / `MIGRATION_DATABASE_URL` | Own the development database and its DDL; no superuser, CREATEDB, CREATEROLE or memberships; no migrations are run in 2C |
| `tc_test_allocator` / `TEST_DATABASE_ADMIN_URL` | Connect to separate `travel_concierge_test_admin`; CREATEDB, no superuser/CREATEROLE/memberships; cannot connect to the development database |
| `tc_local_admin` / bootstrap password file | Container initialization and explicit local credential maintenance only; superuser, never supplied to API or test runtime |
| `TEST_DATABASE_URL` | Not generated in 2C; later requires an exact recorded disposable allocation and separate development/test targets |

PostgreSQL's [CREATEDB privilege](https://www.postgresql.org/docs/18/sql-createrole.html)
is cluster-wide, without a database-name-prefix restriction. The allocator can
create databases outside the proposed test prefix and administer its own databases;
this is a limitation, not enforced prefix isolation. It has no role memberships
or development CONNECT permission. Use this credential only in the dedicated
local cluster. A production/shared-cluster allocator would need another design.
The DDL owner can alter/drop its development database; protect its credential.

[database_targets.py](../../packages/shared/database_targets.py) rejects remote
hosts, wrong schemes, missing credentials/ports, query-routing overrides and
unexpected command roles/databases/ports. Its future test-target guard requires an
exact allocated name distinct from development, on the same local server; a
prefix alone is insufficient. No allocation registry, disposable database
creation or cleanup implementation is supplied in 2C. Future callers must prove
recorded ownership before destructive work; passing a name is not ownership proof.
No application-table grants or final integration-test fixtures are invented here.

### Health, verification and retained data

The healthcheck authenticates as the API role over container TCP and executes
`SELECT 1`; it cannot succeed against the initialization-only Unix-socket server.
`verify` additionally uses actual host connections for all three roles, checks
database/user/server identity, privilege/membership/schema boundaries, absence of
application tables, negative API DDL attempts and deliberately wrong credentials/
cross-purpose targets. It reads the actual data directory and cluster identifier
with the separate bootstrap credential. Diagnostics and reports omit raw driver
messages and all passwords/URLs.

To stop only this project's service while retaining the volume:

```powershell
& $localPython -B automation/scripts/local_postgres.py stop
& $localPython -B automation/scripts/local_postgres.py start
& $localPython -B automation/scripts/local_postgres.py verify
```

An existing matching allocation can be resumed. A volume/container with missing
or mismatched ownership labels, different port/image/mount, missing local files,
or changed allocation identity causes refusal. Changing password files does not
change database passwords. Official-image initialization runs only for an empty
data directory; failed partial initialization must be investigated, not repaired
by deleting data or assuming the script will automatically rerun. Never use
`down -v`, prune, volume removal or broad database deletion as a setup step.

Windows/WSL: use Linux containers and Docker-managed named storage, not a Windows
host data-directory bind mount. Desktop file sharing must allow the init script
and private secret files. [.gitattributes](../../.gitattributes) preserves LF for
the Linux initialization script. Exact native Windows/WSL setup remains
machine-specific; no new WSL distribution or global Docker setting is configured.

### Local credential rotation

Do not rerun `init`, replace the allocation identity or delete the volume to
rotate credentials. Stop dependent applications, retain the current private files
until successful verification, and connect interactively as the bootstrap user:

```powershell
docker --context desktop-linux compose --project-name travel-concierge-ai-local --env-file infrastructure/docker/.env.local-postgres --file infrastructure/docker/compose.postgres.yaml exec postgres psql -h 127.0.0.1 -U tc_local_admin -d postgres -W
```

Enter the bootstrap password only at the masked prompt. Use psql's `\password
tc_api`, `\password tc_migration` or `\password tc_test_allocator` interactive
commands with a newly generated unique password. Update the corresponding
ignored password file and purpose-specific URL privately, keeping ACLs and
separation intact; verify after each role. Rotate `tc_local_admin` last and update
its file as well. Never put passwords in SQL/shell arguments or history. Keep the
old credential until the server change is confirmed; investigate uncertain
outcomes before repeating changes. This manual rotation procedure is documented
but has not been exercised by 2C verification.

### Evidence and remaining scope

The [2C baseline](../engineering-log/MILESTONE_2C_BASELINE.md) records exact
commands, real SQL evidence, counts and limitations. Docker health/connectivity
establish C1 only. 2D's real readiness separately verifies schema/migration state;
healthy development remains 503 until separately migrated. 2C's historical checks
create no application schema. No production security or sizing is delivered.
The existing offline suite remains
independent of Docker/PostgreSQL and blocks application network connections.

## Checkpoint 2D: synthetic contracts and guarded migrations

Read the accepted specification and verify the exact 2C resource identities
before allocation. Do not restart/recreate PostgreSQL, rerun initialization,
delete its volume, or change role memberships. The unchanged 2C helper's `verify`
still checks development's empty schema. No development migration is run or
exposed by the 2D runner.

### Explicit disposable allocation

The [allocator](../../automation/scripts/allocate_test_database.py) requires a
previously absent ignored directory. Rerunning against it refuses to proceed.
These allocations were executed during 2D; **do not rerun against these existing
directories**:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/allocate_test_database.py --directory tmp/milestone-2d/allocated
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/allocate_test_database.py --directory tmp/milestone-2d/verified
```

For separately authorized fresh verification choose a new directory below ignored
`tmp/`. The tool records allocation intent before creating a unique
`travel_concierge_test_<random-id>` database using `TEST_DATABASE_ADMIN_URL`.
It checks the exact new OID/owner, then uses the existing bootstrap superuser
solely for that database's comment, access restriction and ownership handoff to
`tc_migration`. PostgreSQL requires SET ROLE authority to create a database owned
by another role; CREATEDB alone is insufficient. No cluster membership is added.
See [PostgreSQL CREATE DATABASE](https://www.postgresql.org/docs/18/sql-createdatabase.html).

The migration owner restricts the new public schema and grants API USAGE. The
tool writes `allocation.json` with name, random allocation marker, PostgreSQL
OID, owner, host/port and cluster system identifier. An adjacent explicitly
selected ignored environment file holds separate API/test and migration URLs;
credentials are reused privately from the existing role files, never printed.
The directory/files use the existing private Windows ACL utility.

Intent/record/marker are local operational safeguards. Host administrators and
the bootstrap credential remain trusted. Before destructive work, also recheck
the owned container/volume/cluster identity. Online guards compare the actual
database, current DDL role, OID, owner and server-side random comment on the same
connection/transaction as DDL. Neither a prefix nor a guessed filename authorizes
deletion. The runner has no database deletion, arbitrary revision/stamp or
development-target command. Interrupted allocations remain for investigation.

### Installed migration resources and commands

[alembic.ini](../../database/migrations/alembic.ini), the environment, template
and initial revision are packaged under the database root. The
[runner](../../database/migration.py) resolves installed resources, without
checkout-relative imports or a URL in INI. Offline commands read no database
settings and open no connection:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration heads
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration history
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration sql
```

Online `MIGRATION_DATABASE_URL` must come explicitly from process variables or
`--env-file`; process values win. There is no fallback to `DATABASE_URL`. The
URL must match the allocation's IPv4 loopback, port, exact disposable database
and DDL role, without query overrides. Online raw `alembic -c ...` execution is
refused without the runner's verified connection/allocation. Alembic supports
passing an existing connection via configuration attributes; see its
[programmatic configuration](https://alembic.sqlalchemy.org/en/latest/api/config.html).

These are command forms for an explicitly verified disposable target. **Downgrade
destroys all draft rows.** Do not run a new round trip on retained review data.

```powershell
$record = 'tmp/milestone-2d/verified/allocation.json'
$privateEnvironment = 'tmp/milestone-2d/verified/.env.allocated-postgres'
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration upgrade --env-file $privateEnvironment --allocation $record
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration check --env-file $privateEnvironment --allocation $record
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration downgrade --env-file $privateEnvironment --allocation $record
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m travel_concierge_database.migration upgrade --env-file $privateEnvironment --allocation $record
```

The actual complete round trip ran through the focused live pytest fixture using
this same guarded runner; the baseline distinguishes executed commands from these
forms. First upgrade creates only `public.trip_drafts` and Alembic's version table
at `20261201_0001`. Runtime gets only trip SELECT/INSERT, version SELECT and schema
USAGE. No UPDATE, DELETE, TRUNCATE, schema administration, database creation or
future-table/default privileges are granted. The migration role owns DDL. UUID4
comes from the application; PostgreSQL supplies `CURRENT_TIMESTAMP` into
TIMESTAMPTZ. Sessions set UTC. The named check permits 1-120 characters; API/domain
also trim and reject whitespace-only labels. No startup/readiness migration runs.

The drift filter excludes only Alembic's own version table in explicit/default
public-schema reflection. Alembic does not detect every possible constraint or
security drift. Explicit catalog/grant assertions supplement it; this is not a
full schema integrity audit.

### Focused tests and retained evidence

Offline discovery remains unit/contract only. Live collection performs no
connection/credential reads. Explicit live execution without both target files
fails; it never silently skips or substitutes SQLite.

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/unit tests/contract -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ozbxKZ/milestone-2d-offline'
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/integration/test_checkpoint_2d.py -q --tb=no --checkpoint-2d-allocation tmp/milestone-2d/verified/allocation.json --checkpoint-2d-env-file tmp/milestone-2d/verified/.env.allocated-postgres
```

The live fixture requires an empty new allocated schema, then upgrade, synthetic
row, downgrade/base, re-upgrade/empty, drift inspection, denied privileges and
in-process API POST/GET/readiness. It writes sanitized fields only. It retains
the database and final synthetic draft for review, so rerunning against that same
record fails the initial emptiness guard. Allocate afresh only when separately
authorized. No deletion/cleanup implementation is introduced in 2D.
Both databases remain on the existing owned cluster, without Docker resource
changes. The separately authorized 2E section below adds independent-connection/
app-recreation commit proof, pre-commit failures, controlled faults and repeat runs.
Neither the synthetic API nor these controls are production-ready.

## Checkpoint 2E: sequential failure and isolation suites

2D passed independent review. Read the [2E baseline](../engineering-log/MILESTONE_2E_BASELINE.md)
for exact retained identities and evidence. Before live tests, compare the reviewed
source hashes, container/image/volume/cluster identities, role privileges and the
original 2D row hashes. Keep development and the two original 2D allocations
unchanged. The checkpoint runner requires the sanitized, owner-verified preflight
record at ignored `tmp/milestone-2e/database-before.json`; it compares actual
2C verification to that record before allocation. This is an existing local
checkpoint workflow, not a portable database bootstrap or CI service.

Offline tests need no database or credentials. The collection guard caches the
Windows stdlib platform probe, then prohibits application collection network,
process and private configuration access. An explicitly selected live case with
missing target configuration fails with exit 1, without a silent skip.

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest tests/unit tests/contract -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-9FKOSN/milestone-2e-offline-verified' --junitxml tmp/milestone-2e/offline-tests.xml
```

The [PostgreSQL runner](../../automation/validation/run_postgres_tests.py) accepts
only a previously absent directory beneath ignored `tmp/milestone-2e`. It reuses
the unchanged guarded allocator and existing credentials. Each run receives three
separate new databases: application (ordinary tests and real commits), migration
(destructive schema/fault cases), and regression (unchanged 2D tests). Each has a
recorded random identity, PostgreSQL OID, migration owner and cluster identity.
Neither development nor old 2D databases can serve as these fixture targets.

These commands were executed; their directories now exist and must not be reused:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/run-1 --order normal
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/validation/run_postgres_tests.py --directory tmp/milestone-2e/run-2 --order reverse
```

Only a separately authorized rerun should choose new absent directories. The
runner first collects all live nodes without connection/credential work, then
executes every integration/migration case sequentially. `reverse` reverses the
entire collected node list, including parametrizations and the 2D regression
module. Separate invocations obtain fresh targets; they do not reuse a rollback
fixture as evidence of an independent committed write.

Ordinary tests use one outer connection transaction with request sessions joining
through `create_savepoint`, then close sessions and roll back the outer transaction.
No requests share that connection concurrently. The committed proof uses real
request transactions, a separate engine/backend PID, disposal/recreation of the
app, and a GET of the same UUID. A test-only repository exception after flush
proves actual rollback through an independent connection, without a savepoint
override. See the approved [SQLAlchemy isolation recipe](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites).

Failure tests manipulate revision metadata only on fresh owned allocations and
restore it in finally blocks. Missing-schema/downgrade tests use the separate
migration database. The approved revision file/history is never rewritten.
Pool exhaustion uses a held local connection and finite pool wait; statement
timeouts use an explicitly removed test-only SQLAlchemy event to send a slow
query under the session's 50ms statement timeout. PostgreSQL reports 57014;
see [statement timeout](https://www.postgresql.org/docs/18/runtime-config-client.html).
Rejected disposable-target credentials and an exclusively bound, nonlistening
loopback socket exercise unavailability/refusal without stopping PostgreSQL.
The five-second refusal allowance is a local test bound, not a production SLO.

The sole implementation correction maps undefined-table SQLSTATE 42P01 to the
approved 503 `database_unavailable` envelope. Other programming and integrity
faults retain 500. The failing test/root cause were recorded before the handler
edit; no schema, API fields, endpoint or migration revision changed.

Fixture teardown deletes only registered synthetic row UUIDs after verifying the
exact new database/owner/OID/marker on that transaction. In 2E context only, the
unchanged 2D regression tests' new synthetic row is removed from the fresh
regression allocation; historical 2D evidence/data remains intact. After every
test, application rows and API/idle-transaction connections must be zero. After
the suite, all three targets must have zero rows/connections and the correct head.
Failures remain failures; the runner does not broadly clean up a failed database.

Each run retains its private manifest/configuration, allocation records,
sanitized `test-results.jsonl`, `pytest-output.txt`, `acceptance-evidence.json`,
test order and summary. Never publish private environment files. All nine 2E
allocations (three diagnostic plus six final) remain for review; none is deleted.
No Docker resource is restarted/removed. 2F and production remain unauthorized.
