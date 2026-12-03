# ADR-0002: Python API and database conventions

**Status: Accepted — Owner Approved 2026-11-10**

- Date: 2026-11-10.
- Approval recorded: 2026-11-16, from the owner's explicit instruction approving
  this ADR and the revised Milestone 2 specification on 2026-11-10.
- Related decision: **OPEN-14 is partially decided for Milestone 2**. Its Python
  API/database conventions are accepted; frontend, worker and other packaging
  concerns remain open. OPEN-14 is not fully closed.
- Authority: [approved Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
  especially sections 3, 7-11 and 14; [accepted ADR-0001](ADR-0001-monorepo-architecture.md);
  [agent instructions](../../AGENTS.md).
- Companion: [Milestone 2 implementation specification draft](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md).
- Lifecycle: accepted engineering direction. Checkpoint 2B implementation and
  packaging/tests are recorded in the [2B engineering log](../engineering-log/MILESTONE_2B_BASELINE.md).
- Subsequent owner task (2026-12-01): 2B independently reviewed and accepted for
  progression; 2C's local PostgreSQL environment/verification was authorized.
  See the [2C log](../engineering-log/MILESTONE_2C_BASELINE.md).
- Subsequent owner task: 2A-2C accepted for progression; authorize 2D's approved
  contracts/migrations and bounded checks only. See the
  [2D log](../engineering-log/MILESTONE_2D_BASELINE.md). 2E, production and
  financial operations remain gated. Accepted technical direction below is unchanged.
- Current owner task (2026-12-02): 2D passed independent review; authorize only
  2E testing and minimum corrections to approved behavior. See the
  [2E log](../engineering-log/MILESTONE_2E_BASELINE.md). 2F remains pending;
  no accepted technical convention or OPEN disposition is changed.

## Context and observed repository (historical 2A observations)

The working branch is `feat/milestone-2-api-database`, at commit
`1ebe7e3` when inspected; the working tree was clean before this task.
The actual repository contains the foundation directories and documentation.
[services/api/](../../services/api/), [database/](../../database/),
[packages/domain/trips/](../../packages/domain/trips/),
[packages/shared/](../../packages/shared/), and [tests/](../../tests/) have
structural placeholders, with no application modules or dependency manifests.
No project dependency resolution or PostgreSQL connectivity has been established.

The [system overview](../architecture/SYSTEM_OVERVIEW.md) retains three backend
roles: API, agent worker, and background worker. This proposal develops only the
API and local persistence boundary. It does not move directories, add an
application layer, or configure the workers. The foundation-era branch reference
in [local setup](../development/LOCAL_SETUP.md) is historical for that task; the
owner's current task names the feature branch above. No branch change is needed.

## Accepted defaults and considered alternatives

The owner accepted the recommended defaults below for the bounded Milestone 2
direction. Original recommendation wording and alternatives are retained as
decision context; alternatives are not additional selected defaults. Rationale
is based on repository constraints and primary documentation, not benchmarks.
Acceptance is not evidence that every future capability has been implemented.

### 1. Package layout and imports

Recommend **one private backend distribution**, provisionally named
`travel-concierge-backend`, built from the existing component directories.
Use explicit setuptools package mappings and regular Python packages:

| Proposed import root | Existing physical owner | Intended contents |
| --- | --- | --- |
| `travel_concierge_api` | [services/api/app/](../../services/api/app/) | Factory, lifespan, HTTP routers, dependencies, middleware |
| `travel_concierge_database` | [database/](../../database/) | ORM metadata/models, sessions, repositories, migration assets |
| `travel_concierge_domain` | [packages/domain/](../../packages/domain/) | Initially only narrow trip-draft validation/contracts |
| `travel_concierge_shared` | [packages/shared/](../../packages/shared/) | Configuration, exceptions, explicit request/response schemas |

These are import names, not new directories or layers. Later implementation would
add package markers only in implemented roots/subpackages and maintain an explicit
package allowlist. Exclude placeholders, tests, frontends, infrastructure, unused
packages and secrets from the wheel. Include the required Alembic script/config
assets deliberately. Setuptools supports package-to-directory mappings, although
the mapping must be verified for this repository. [Setuptools package discovery](https://setuptools.pypa.io/en/latest/userguide/package_discovery.html).

Use absolute project imports, such as `travel_concierge_api.main`, rather than
`app`, `database`, `services`, or `packages` as public import roots. No `sys.path`
mutation, working-directory import trick, or project-wide `PYTHONPATH` is allowed.
Before API work, prove editable and wheel package imports from outside the
checkout and inspect the wheel contents. This is a 2B gate, not a claim that the
proposed mapping has already been built successfully. Define the migration
resource inclusion policy in 2B; when actual migration assets are added in 2D,
also prove their installed resource paths from outside the checkout.

| Alternative | Advantages | Disadvantages / implementation consequence |
| --- | --- | --- |
| Recommended: mapped, project-specific packages in one distribution | Preserves the approved physical tree; avoids generic import names; one initial dependency graph | Explicit mappings and resource inclusion need maintenance and editable/wheel parity checks |
| Direct imports matching `services`, `packages`, `database` | Little mapping configuration | Generic names and checkout-root imports can hide packaging faults; requires strict discovery and outside-checkout tests; not preferred |
| Conventional new `src/travel_concierge/` tree | Straightforward discovery and one namespace | Would relocate or wrap the approved components; requires separate architectural authorization and is not proposed here |
| Separate distributions and workspace members per component | Independent dependency/release boundaries | Multiple manifests and internal version coordination before there is a demonstrated need; defer rather than initialize every placeholder |

### 2. Packaging, dependencies and editable development

Recommend a root `pyproject.toml` using standard project metadata and a
PEP 517/660-capable **setuptools** backend. Keep build-system, runtime dependency,
development dependency and tool configuration concerns distinct. Do not add
legacy executable setup scripts or custom import loaders. The build backend
supports editable development; metadata/package changes can require a reinstall.
[Setuptools configuration](https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html),
[editable installs](https://setuptools.pypa.io/en/latest/userguide/development_mode.html).

Recommend **uv** for project environment/lock management, with one committed
`uv.lock`. Maintain direct requirements in the project metadata and test/build
tools in a development group. Lock transitive versions; do not hand-edit the lock
or keep a second independently maintained requirements lock. This introduces a
development tool accepted for this Milestone 2 scope. uv supports
editable project installation and a locked sync that rejects stale metadata.
[uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/).

Proposed runtime dependencies are FastAPI, Uvicorn, Pydantic, pydantic-settings,
SQLAlchemy, Psycopg 3, Alembic, and AnyIO if directly used for lifecycle offloading.
Proposed development dependencies are pytest, HTTPX, and the build tools needed
for wheel smoke checks. Do not independently override FastAPI's Starlette/AnyIO
compatibility constraints. Do not install auth, supplier, agent, tracing-provider,
Redis, vector, cloud or payment packages in Milestone 2.

Retain the observed Python 3.11 line for this checkpoint, provisionally declaring
`>=3.11,<3.12` until a wider matrix is tested. Use Pydantic 2-compatible FastAPI,
SQLAlchemy 2-style ORM APIs, a compatible Alembic release and Psycopg 3. Exact
stable versions, tool version, backend build requirement and hashes must be
resolved and recorded in 2B after authorization; no invented pins or successful
resolution are asserted now. Do not select a prerelease from a development-docs
header. Future Python upgrades need a deliberate compatibility review.

| Alternative | Advantages | Disadvantages / consequence |
| --- | --- | --- |
| Recommended: uv + setuptools | One project lock/environment workflow while retaining explicit layout support | New local tool and mapping validation; isolated build requirements also need deliberate version control |
| pip + pip-tools + setuptools | Familiar editable install and hashed requirements workflows | Additional compile/sync conventions; decide development versus runtime lock inputs and enforce consistency |
| Poetry or PDM | Integrated dependency and environment workflows | Another supported option, but no project-specific evidence justifies their conventions over the proposed default |
| Unlocked `pip install -e .` alone | Quick editable development | Does not provide a complete reproducible transitive environment; insufficient as the sole dependency policy |

After approval, the intended uv workflow is lock, review the resolved graph, then
`uv sync --locked` and `uv run --locked ...`. Sync normally installs the project
editable; non-editable wheel installation must also be tested. None of these
commands is run in 2A. uv exact sync can remove undeclared packages from an
existing environment: inspect the existing virtual environment and explicitly
adopt or replace it during an authorized setup task, never silently delete it.
Record the tested uv/build backend version as well as the runtime lock.
[uv project workflow](https://docs.astral.sh/uv/guides/projects/).

### 3. FastAPI organization and configuration

Recommend `create_app(settings=..., dependencies=...)` in the blueprint's
`services/api/app/main.py`, with lifespan in `lifespan.py`, router registration
under `api/`, `api/v1/trips.py` for the demonstration, dependencies in
`api/dependencies.py`, and request/error handling in `middleware/` as needed.
Health router filenames inside the existing API directory are implementation
details, not a new architecture. Shared settings/schemas stay in their existing
package; domain rules stay in trips; ORM and repositories stay in database.

Imports must not connect to a database, start a server, read credentials, create
tables, or migrate. Validate injected/process settings at app construction;
use a lifespan context to create and dispose process-local resources. A validly
configured app can start while PostgreSQL is unavailable, so liveness remains
observable and readiness fails truthfully. Never migrate during startup.
FastAPI documents lifespan as its startup/shutdown mechanism.
[FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/).

Use typed pydantic-settings configuration, environment variables by default and
an explicitly chosen optional local environment file. No automatic ancestor-file
search, placeholder database URL, or settings dump. Initially allow local/test
mode only, validate the PostgreSQL/Psycopg dialect and complete DSN, and redact
validation errors before logs. Existing provider placeholders impose no runtime
requirements. [Pydantic settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/).

Alternative module-global app/engine construction is shorter but hides import
side effects and test configuration. A factory adds explicit injection points and
is preferred. Async HTTP endpoints can coexist later without changing the
current synchronous database recommendation.

### 4. Synchronous access and PostgreSQL driver

Recommend **synchronous SQLAlchemy sessions with Psycopg 3**, using the explicit
`postgresql+psycopg` dialect. Use ordinary `def` for database-bound route handlers
and dependencies; do not call blocking database operations directly from an
`async def` handler. FastAPI runs normal route/dependency functions in its worker
thread pool; ordinary helper calls do not gain automatic offloading.
[FastAPI concurrency](https://fastapi.tiangolo.com/async/).

This reduces async session/event-loop complexity for a small local persistence
checkpoint; it is an engineering judgment, not a throughput claim. Async is a
later alternative if measured workload warrants it. Psycopg's SQLAlchemy dialect
can support either engine style, so the driver need not force that decision.
[SQLAlchemy Psycopg dialect](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#module-sqlalchemy.dialects.postgresql.psycopg).

| Option | Advantages | Disadvantages / consequence |
| --- | --- | --- |
| Recommended: synchronous SQLAlchemy + Psycopg 3 | One synchronous runtime/migration/testing model; straightforward request transactions | Blocking work occupies worker threads; bounded pooling/timeouts and later measurement are necessary |
| Async SQLAlchemy + Psycopg 3 | Async I/O path without changing driver family | Async session lifecycle, dependency and fixture rules; blocking work must still be identified; no measured need yet |
| Async SQLAlchemy + asyncpg | Another supported async PostgreSQL approach | Additional driver choice and async migration/test setup; no comparison performed to justify selection |
| Synchronous psycopg2 | Established alternative | Different driver/API; no repository constraint requires it; avoid relying on an ambiguous default PostgreSQL dialect |

For Windows local development, propose `psycopg[binary]` to avoid requiring a
compiler/libpq toolchain. Pure Python requires libpq; a local C build requires
additional tooling. Binary availability must be checked for the actual Python,
architecture and deployment target. This does not settle production packaging
or the lifecycle of bundled libraries. [Psycopg installation](https://www.psycopg.org/psycopg3/docs/basic/install.html).

### 5. Session, transaction and error ownership

Create one engine/session factory per app process, not a global Session. A
request dependency yields a fresh session and always closes it; rollback any
uncompleted transaction on failure. Never share a session concurrently, use
thread-local scoped sessions, or hand a request session to a worker. Assume no
thread affinity across dependency callbacks. SQLAlchemy documents Session as
mutable transaction state requiring controlled ownership.
[SQLAlchemy session basics](https://docs.sqlalchemy.org/en/20/orm/session_basics.html).

The API use-case orchestration owns one explicit write transaction; domain
validation receives narrow repository operations without HTTP or ORM imports.
Repositories flush/refresh as needed but do not commit. Commit completes before
returning HTTP 201; a dependency's post-response cleanup must never be the first
commit point. Use `expire_on_commit=False` locally and return explicit immutable
response data, not lazy ORM objects. Dispose pooled resources on shutdown;
offload any blocking lifecycle work explicitly.

Recommended errors distinguish request validation, missing records, database
unavailability and unexpected persistence faults. Responses/logs must not expose
SQL, DSNs, input bodies or driver exceptions. No implicit write retries: even
this demonstration must not teach retrying an uncertain commit as a safe default.
The companion specification defines the exact proposed HTTP contracts.

Alternative commit-on-dependency-teardown is compact but can separate failure
from the successful response. Repository-level commits make multi-step rollback
harder. A process-global Session risks cross-request contamination. None is
recommended. This is a local transaction policy, not a booking/payment design.

### 6. Migrations

Recommend one Alembic revision chain under [database/migrations/](../../database/migrations/),
including its configuration, environment script, revision template and versions.
Read the URL from validated settings at execution time; never embed credentials
in migration configuration. Resolve paths independently of the caller's working
directory. Use SQLAlchemy metadata from the database package, deterministic
constraint names and a single initial head. No ORM `create_all` replacement for
migrations and no migration execution by application startup.

Review every autogenerated revision, particularly downgrade/data loss, type and
constraint changes. Autogeneration produces candidate migrations, not proof of
correctness; Alembic documents detection limitations and its drift-check command.
[Alembic autogeneration and check](https://alembic.sqlalchemy.org/en/latest/autogenerate.html).

Alternative manual-only revisions offer full control but more transcription work;
use manual edits/review either way. Schema creation in test fixtures without
Alembic misses upgrade/downgrade defects and is not adequate migration evidence.
The proposed initial downgrade is destructive and restricted to disposable local
test databases; no production downgrade policy is decided.

### 7. Tests and isolation

Recommend pytest with explicit markers (`unit`, `contract`, `integration`,
`migration`), strict marker validation, and `--import-mode=importlib`. Run against
installed packages without path mutation; pytest recommends importlib mode for
new projects. [pytest integration practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html).

Use the FastAPI TestClient as a context manager so lifespan executes. HTTPX/
Starlette/FastAPI versions must be resolved together. Offline tests inject
explicit test doubles; they cannot count as PostgreSQL evidence.
[FastAPI testing lifespan](https://fastapi.tiangolo.com/advanced/testing-events/).

Use real PostgreSQL, not SQLite, for persistence/migration acceptance. Allocate
disposable test databases separate from local development, with guarded names
and ownership. For ordinary sequential integration tests, use an outer
connection transaction and sessions joining through `create_savepoint`, then
rollback at teardown. SQLAlchemy documents this external-transaction test
pattern. [SQLAlchemy test transactions](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites).

Separately test real commits using fresh connections/app instances, because
savepoint fixtures cannot demonstrate durable commits. Migration round trips use
their own empty database outside the rollback fixture. Concurrent requests must
not share its single connection; run separately with independent sessions.
Default to sequential DB tests; enabling parallel workers requires per-worker
isolation. The companion specifies guards, cleanup, failure cases and checkpoints.

## Consequences, risks and owner decisions

Benefits proposed are consistent component ownership, explicit installation,
bounded request transactions and inspectable migration evidence. Costs include
mapped-layout packaging checks, introducing a lock tool, managing test databases,
and supporting two test environments. These benefits have not been benchmarked.

No dependency conflict has been demonstrated because nothing was installed or
resolved. Risks include Python support/version bounds, Psycopg wheel availability,
FastAPI/Pydantic/Starlette/HTTPX compatibility, editable/wheel differences, Alembic
resource inclusion, blocking calls, unbounded pool waits and destructive test
cleanup. The companion risk register gives verification gates and mitigations.

The owner's 2026-11-10 approval accepts the package/import mappings, build/lock
workflow, initial Python support, synchronous driver/session approach,
migration/test conventions, and companion's bounded API/schema/local limits.
Only the Python API/database portion of OPEN-14 is decided for Milestone 2;
JavaScript conventions, workers and other packaging concerns remain open.
**OPEN-14 is not fully closed.**

The other 16 decision dispositions remain unchanged. This ADR selects
no supplier, identity/payment provider, production region/sizing, financial state
machine, authorization policy or CI/release gate. Independent review and explicit
implementation authorization remain required per checkpoint; the current owner
task now authorizes 2E only after independent acceptance of 2D. Later checkpoints
and production operations remain gated.
