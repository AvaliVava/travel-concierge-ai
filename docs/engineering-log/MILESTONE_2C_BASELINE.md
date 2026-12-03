# Milestone 2C baseline: local PostgreSQL environment

Recorded: 2026-12-01. Status: implemented and locally verified for **C1**;
awaiting independent review. Checkpoint 2D remains pending.

Authority: the complete [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
[accepted ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md),
the [accepted Milestone 2 specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md),
and the owner's explicit 2C task. The owner states 2B was independently reviewed
and accepted for progression; its [historical evidence](MILESTONE_2B_BASELINE.md)
is preserved. Codex supplied the bounded implementation and checks below.

## Branch, preflight and scope

- Branch: `feat/milestone-2-api-database`.
- HEAD: `1ebe7e308dc904bc8e32db06beb5db40b3e803cf`, unchanged from 2B.
- Initial Git status: 12 tracked modifications and 30 untracked paths, the existing
  42-path 2B change set. All 150 Git-visible files were hashed before 2C edits.
- Complete required documents were read before implementation; Docker directories
  had only placeholders, with no PostgreSQL configuration or project data.
- Initially Docker's Linux pipe was absent. `docker desktop start --timeout 45`
  succeeded, without global configuration changes. Subsequent inspection found
  only the existing exited `hello-world` container `stupefied_allen`, no volumes,
  no PostgreSQL process/listener on 5432, and only default Docker networks.
- Verified context: `desktop-linux`, local pipe
  `npipe:////./pipe/dockerDesktopLinuxEngine`; Docker Engine 29.9.3, Compose 5.7.0,
  Linux `x86_64`. `wsl --list --verbose` reports `docker-desktop` Running, version 2.
- Exclusive host-port binding and exact allocation labels were checked before
  any project service/volume creation. No existing resource was overwritten.

Only a local database service, role initialization, target/credential guards,
offline tests and sanitized live validation are added. No application table,
migration, persistent trip endpoint, test-database allocation/deletion framework,
authentication, agent, provider, cloud or financial capability is implemented.
The original API factory/settings/session modules and readiness behavior remain
unchanged. Readiness defaults to **503**, even with this healthy database.

## Exact image and runtime identities

| Item | Observed value |
| --- | --- |
| Official image tag | `postgres:18.7-trixie` |
| Pinned platform manifest | `sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3` |
| Observed `postgres:18` multi-platform index | `sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328` |
| Platform / base | `linux/amd64`, Debian trixie |
| Server-reported version | `18.7 (Debian 18.7-1.pgdg13+5)` |
| Compose project / service | `travel-concierge-ai-local` / `postgres` |
| Container | `travel-concierge-ai-local-postgres-1` |
| Container ID | `a4dcc88542a01f3a7daba799c279a9f110a5d0d8d264eb6a96bafbb932ad2d4b` |
| External named volume | `travel-concierge-ai-local-pg18-data`, local driver |
| Docker-managed volume mountpoint | `/var/lib/docker/volumes/travel-concierge-ai-local-pg18-data/_data` |
| Container volume destination | `/var/lib/postgresql` |
| SQL-reported data directory | `/var/lib/postgresql/18/docker` |
| Database system identifier | `7714354641624707115` |
| Host binding | `127.0.0.1:5432` to container TCP 5432 only |
| Restart policy | `no` |

Image registry metadata for both `postgres:18` and `postgres:18.7-trixie`
identified the same amd64 manifest, version 18.7 and source revision
`31f4af9d429410ba4ad1f6e394daecd9ae7edfa7`. The exact tagged manifest was
pulled, inspected and exercised; no major-version substitution occurred.
The [official image documentation](https://hub.docker.com/_/postgres) explains
the PostgreSQL 18 volume/data-directory layout. The tag matches the observed
host platform and the accepted major direction; it is not a production choice.

Actual Docker port-binding metadata:

```json
{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5432"}]}
```

The named volume has project-owner and unique allocation labels. The helper
requires exact matching labels for reuse, validates container image/port/mount,
uses an external volume and `--no-recreate`, and provides no deletion command.

## Credentials and role evidence

Initialization generated four unique 64-character random passwords. Only ignored
files hold credentials/URLs: the private Docker secret directory and local
environment file described in [local setup](../development/LOCAL_SETUP.md).
Windows ACLs restrict access to the current user, SYSTEM and Administrators.
Examples retain empty values only. No credential or URL is copied into this log.
No new Python dependency was installed; the existing isolated Python 3.11.9
backend environment and locked 2B packages were reused.

| Connected identity | Actual database | Superuser | CREATEDB | CREATEROLE | Public-schema CREATE | User tables |
| --- | --- | --- | --- | --- | --- | --- |
| `tc_api` | `travel_concierge_dev` | false | false | false | false | 0 |
| `tc_migration` | `travel_concierge_dev` | false | false | false | true | 0 |
| `tc_test_allocator` | `travel_concierge_test_admin` | false | true | false | true | 0 |

Each role completed real SQL for database/user/server identity and a constant
result of 1. API `SELECT 1` also succeeded independently after all negative
connection checks; the authenticated Docker healthcheck executes `SELECT 1`.
All three roles have no role memberships, replication or BYPASSRLS authority.
API lacks database/schema CREATE and temporary-object authority. Actual API
`CREATE DATABASE` and `CREATE SCHEMA` attempts returned SQLSTATE **42501** and
created nothing. Migration owns development; test administration is separate.

Deliberately wrong API credentials were rejected. The allocator was denied a
development connection; API was denied a test-admin connection. On this driver
build connection-time exceptions provide no SQLSTATE, so verification recognizes
the specific authentication/permission category internally without printing or
storing driver text. Connection refusal/timeout does not count as those expected
failures. SQL-statement privilege denials do expose 42501. Server identity and a
successful API connection are rechecked; no fallback database is used.

The separate `tc_local_admin` bootstrap superuser initializes the empty owned
cluster and permits explicitly documented local credential maintenance. It is
not an API/migration/test-runtime URL. The init script uses only the local Unix
socket, verifies existing role attributes/owners, never resets existing role
passwords, and can rerun idempotently. Re-executing it and then restarting the
owned service preserved credentials, roles, container ID, volume and system ID.

## Exact verification commands and results

Commands run from the repository root. Preflight commands, including the required
non-destructive Desktop startup, included:

```powershell
git branch --show-current
git rev-parse HEAD
git status --short --untracked-files=all
docker context show
docker context inspect --format '{{json .Endpoints.docker.Host}}'
docker version --format '{{json .}}'
docker desktop status
docker desktop start --timeout 45
docker info --format 'OSType={{.OSType}} Architecture={{.Architecture}} ServerVersion={{.ServerVersion}} OperatingSystem={{.OperatingSystem}}'
docker compose version
docker buildx imagetools inspect postgres:18
docker buildx imagetools inspect postgres:18.7-trixie --raw
wsl --list --verbose
```

The initial engine probes reported unavailable pipe/status; after Desktop start,
the engine/platform checks passed. No conflict required destructive resolution.
Other preflight inspections checked containers, volumes, networks, images and
Windows processes/listeners; snapshots are ignored scratch evidence.

The implemented local workflow was actually executed:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py init --port 5432
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py preflight
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py start
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py verify
docker --context desktop-linux compose --project-name travel-concierge-ai-local --env-file infrastructure/docker/.env.local-postgres --file infrastructure/docker/compose.postgres.yaml exec -T postgres bash /docker-entrypoint-initdb.d/10-local-roles.sh
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py stop
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py start
& .\tmp\milestone-2b\editable\Scripts\python.exe -B automation/scripts/local_postgres.py verify
```

All final commands exit **0**. `preflight` renders Compose as JSON and validates
the project/service, image/platform, port/binding, volume/data layout, ownership,
restart policy, secrets and SQL healthcheck. `start` waits for healthy status.
Each final live `verify` reports **23 passed validation groups** (not pytest
tests): health 1; three roles times identity/attributes/membership/schema/empty
tables 5; API denied DDL 2; connection-negative checks 3; reconnect 1; actual data
directory/system ID 1. No live group is skipped. The project-only stop/start
retained the exact container, volume and system identifier; this proves cluster
storage retention, not future application-row persistence.

The first live run stopped at the connection-negative category assertion because
SQLSTATE was absent. A sanitized diagnostic confirmed `OperationalError` and
null SQLSTATE. The validator was corrected and offline negative-category tests
added; the final live run passes. No credentials were printed during diagnosis.

Offline command (existing 2B regression tests plus focused 2C guards):

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -B -m pytest -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-ozbxKZ/milestone-2c-pytest' --junitxml tmp/milestone-2c/offline-tests.xml
```

Result: **132 passed, 1 warning in 3.33s**, no failures/skips; **67 existing 2B tests**
plus **65 new 2C offline cases**. The existing Starlette HTTPX deprecation warning
remains visible; no new library was added. New cases cover target/scheme/credential
validation, exact development/test separation, allocated-name requirements,
configuration absence/mismatch, credential uniqueness, occupied/invalid ports,
Compose binding/image/mount/restart/health contracts, unowned volumes, existing
credential protection and sanitized native/connection errors. They do not start
Docker or connect to a database. The original FastAPI import/lifespan, error,
liveness/readiness and package checks continue to pass.

Additional exact final metadata/static commands:

```powershell
docker --context desktop-linux inspect travel-concierge-ai-local-postgres-1 --format 'ID={{.Id}} Health={{.State.Health.Status}} Bindings={{json .HostConfig.PortBindings}} Restart={{.HostConfig.RestartPolicy.Name}}'
docker --context desktop-linux image inspect postgres:18.7-trixie@sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3 --format 'ID={{.Id}} OS={{.Os}} Architecture={{.Architecture}} RepoDigests={{json .RepoDigests}}'
docker --context desktop-linux volume inspect travel-concierge-ai-local-pg18-data --format 'Name={{.Name}} Driver={{.Driver}} Mountpoint={{.Mountpoint}} Labels={{json .Labels}}'
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

Final static counts, source-preservation evidence and inventory are recorded
below. No test result is inferred from the container's health alone.

## Limits and C1 assessment

**C1 met:** the intended PostgreSQL 18.7 container is healthy and real host-side
connections confirm the intended database identities/server version and actual
SQL success. This is local connectivity acceptance only, pending independent
review of 2C. It does not accept 2D or establish application readiness.

- CREATEDB is cluster-wide, without prefix isolation. The allocator cannot access
  development but can create/administer databases it owns. See PostgreSQL's
  [role attributes](https://www.postgresql.org/docs/18/sql-createrole.html).
- The future test-target helper validates an exact supplied allocation name;
  it does not prove ownership or implement a registry. No disposable database
  allocation/cleanup exists. A prefix or caller-supplied name cannot authorize
  future deletion without recorded ownership and review.
- Local administrators, Docker access and the Desktop/WSL VM are trusted. These
  private file-backed credentials and SCRAM authentication are local controls;
  no TLS, production security, image-security assessment, backup/restore or sizing
  acceptance is claimed. Manual password rotation is documented but untested.
- Connection-negative classification uses this image's observed English libpq
  categories when SQLSTATE is absent; locale/driver changes require verification.
- Initial roles/databases are idempotent only within this owned local cluster.
  Official-image init does not automatically repair a nonempty failed data
  directory. Ownership/configuration mismatches stop the helper, without deletion.
- Schema revision checks, application tables/grants, migrations, persistence,
  committed-row proofs and full integration fixtures remain 2D-2F work. Default
  API readiness is still 503. No production-ready capability is claimed.
- No commit, push, merge, branch change, PR, Docker prune, volume deletion,
  unrelated-container modification, supplier/paid API call, cloud operation or
  financial action occurred. Only the public official-image registry was used.

No architecture or accepted API/schema/technology direction was changed. Docker
Desktop required non-destructive startup before the planned engine preflight;
the driver diagnostic correction is recorded above. Stop for independent review.

## Final preservation and static evidence

The scratch audit was executed as:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -I -B tmp/milestone-2c/audit_checkpoint.py
```

Result: exit **0**. It compares against the pre-2C 150-file hash snapshot and the
unchanged, hashed 2B review archive. **28 existing 2B Python/packaging/log files
remain byte-identical**, including all existing API/shared/database modules,
tests, package verifier, project metadata/lock and the 2B engineering log.
Only the 11 scoped documentation/example files listed below were updated.

The Foundation Specification remains byte-identical with SHA256
`587A67264E5DE587A2E74CD382101F68E15D4C400E70B49F9EAD0CD879EC1AC6`.
All **26 acceptance criteria**, identifiers and **2B-2F headings/sequence** are
unchanged. All **17 open-decision rows** in limitations retain their content,
including only the previously accepted Python API/database portion of OPEN-14.
No further OPEN item was decided. Branch/HEAD/index are unchanged; nothing is staged.

The audit verified no current generated password appears in any of the **157
Git-visible files** or in captured container stdout/stderr, and that the rendered
and running healthcheck commands match after normal Compose dollar escaping.
Initialization uses LF. The existing unrelated hello-world container's ID/name/
image/state/ports are unchanged; its image remains present. There is one new
owned volume and one project network, with no unrelated volume/network change.

The initial preservation comparison needed CRLF normalization for line content.
The foundation scan initially mistook the password-file substitution in a YAML
block for a literal secret assignment. The same health command is now expressed
as a quoted YAML string; its running command is unchanged and the validator's
credential patterns were not weakened.

Final foundation validator: **PASS**, exit **0**; **143 blueprint directories**,
**9 required documents**, **351 local Markdown links**, **25 ignore protections**,
empty root environment placeholders, and **157 Git-visible files** scanned with
six credential-pattern groups. This is limited credential detection, not a
security guarantee. `git diff --check`: exit **0**, no output.
Expanded Git status: exit **0**, **12 tracked modifications and 37 untracked
paths**, no staged paths or deletions. No regression suite or live group was
substituted by SQLite, a mock database, or a silent skip.

## Complete 2C file-change inventory

Relative to the preserved pre-2C workspace: **11 existing files modified,
7 created, 0 deleted**. Existing documentation edits update current authorization,
status, setup and evidence references without changing approved technical
requirements. The 42 pre-existing 2B paths remain uncommitted; 11 receive the
document/example updates here and 31 are untouched. The combined Git status has
49 paths, not 49 newly created files.

| Task action | File |
| --- | --- |
| Modified | [.env.example](../../.env.example) |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/README.md](../../automation/README.md) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../../docs/architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/decisions/ADR-0002-python-api-database-conventions.md](../../docs/decisions/ADR-0002-python-api-database-conventions.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../../docs/development/LOCAL_SETUP.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../../docs/limitations/KNOWN_LIMITATIONS.md) |
| Modified | [docs/product-requirements/PROBLEM_STATEMENT.md](../../docs/product-requirements/PROBLEM_STATEMENT.md) |
| Modified | [specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md) |
| Created | [.gitattributes](../../.gitattributes) |
| Created | [automation/scripts/local_postgres.py](../../automation/scripts/local_postgres.py) |
| Created | [docs/engineering-log/MILESTONE_2C_BASELINE.md](../../docs/engineering-log/MILESTONE_2C_BASELINE.md) |
| Created | [infrastructure/docker/compose.postgres.yaml](../../infrastructure/docker/compose.postgres.yaml) |
| Created | [infrastructure/docker/init-local-postgres.sh](../../infrastructure/docker/init-local-postgres.sh) |
| Created | [packages/shared/database_targets.py](../../packages/shared/database_targets.py) |
| Created | [tests/unit/test_local_postgres.py](../../tests/unit/test_local_postgres.py) |

Ignored local artifacts are outside the Git-visible inventory: the generated
credential files/configuration, source/hash snapshots, sanitized SQL reports and
pytest XML/temporary data. No secret values are recorded here. The owned
PostgreSQL container, named volume, project network and pinned image are newly present.
Docker Desktop/WSL is running, and PostgreSQL is left healthy for independent review.

Exact expanded Git status:

```text
 M .env.example
 M AGENTS.md
 M CONTRIBUTING.md
 M README.md
 M automation/README.md
 M docs/architecture/SYSTEM_OVERVIEW.md
 M docs/decisions/ADR-0001-monorepo-architecture.md
 M docs/development/LOCAL_SETUP.md
 M docs/engineering-log/FOUNDATION_BASELINE.md
 M docs/limitations/KNOWN_LIMITATIONS.md
 M docs/product-requirements/PROBLEM_STATEMENT.md
 M specs/features/README.md
?? .gitattributes
?? automation/scripts/local_postgres.py
?? automation/validation/verify_python_package.py
?? database/__init__.py
?? database/session.py
?? docs/decisions/ADR-0002-python-api-database-conventions.md
?? docs/engineering-log/MILESTONE_2B_BASELINE.md
?? docs/engineering-log/MILESTONE_2C_BASELINE.md
?? infrastructure/docker/compose.postgres.yaml
?? infrastructure/docker/init-local-postgres.sh
?? packages/domain/__init__.py
?? packages/shared/__init__.py
?? packages/shared/config.py
?? packages/shared/database_targets.py
?? packages/shared/exceptions.py
?? packages/shared/schemas/__init__.py
?? packages/shared/schemas/errors.py
?? packages/shared/schemas/health.py
?? packages/shared/schemas/trips.py
?? pyproject.toml
?? services/api/app/__init__.py
?? services/api/app/api/__init__.py
?? services/api/app/api/dependencies.py
?? services/api/app/api/health.py
?? services/api/app/lifespan.py
?? services/api/app/main.py
?? services/api/app/middleware/__init__.py
?? services/api/app/middleware/errors.py
?? services/api/app/middleware/request_context.py
?? specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md
?? tests/conftest.py
?? tests/contract/test_api.py
?? tests/unit/test_configuration.py
?? tests/unit/test_imports.py
?? tests/unit/test_lifecycle.py
?? tests/unit/test_local_postgres.py
?? uv.lock
```
