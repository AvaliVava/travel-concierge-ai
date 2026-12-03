# Milestone 2: API and local database implementation specification draft

**Status: Accepted — Owner Approved 2026-11-10**

- Date: 2026-11-10. Checkpoint: **2A, design/specification only**.
- Approval recorded: 2026-11-16. The owner approved this revised specification
  and ADR-0002 on 2026-11-10; that task authorized checkpoint 2B only.
- Subsequent owner task (2026-12-01): 2B independently accepted for progression;
  authorized 2C's local PostgreSQL environment/verification only.
- Subsequent owner task: 2A-2C accepted for progression; authorize 2D only.
  [2D evidence](../../docs/engineering-log/MILESTONE_2D_BASELINE.md) is recorded
  separately; 2E remains pending. Accepted requirements and sequence are unchanged.
- Current owner task (2026-12-02): 2D passed independent review; authorize 2E
  testing and minimum corrections only. [2E evidence](../../docs/engineering-log/MILESTONE_2E_BASELINE.md)
  is recorded separately; 2F remains pending. Requirements and sequence are unchanged.
- Repository: `AvaliVava/travel-concierge-ai`.
- Expected and observed branch: `feat/milestone-2-api-database`.
- Source: the complete [approved Foundation Specification v1.0](../../docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
  particularly sections 3, 6-11 and 14-16.
- Proposed conventions and alternatives: [ADR-0002](../../docs/decisions/ADR-0002-python-api-database-conventions.md).
- Constraints: [AGENTS.md](../../AGENTS.md), [system overview](../../docs/architecture/SYSTEM_OVERVIEW.md),
  [ADR-0001](../../docs/decisions/ADR-0001-monorepo-architecture.md),
  [limitations](../../docs/limitations/KNOWN_LIMITATIONS.md), and
  [local setup](../../docs/development/LOCAL_SETUP.md).

The requirements and original checkpoint sequence below are accepted as the
bounded Milestone 2 direction. The Python API/database portion of OPEN-14 is
decided; frontend/worker and other packaging concerns keep OPEN-14 open. The other
16 decisions remain unchanged. The original 2B task authorized implementation,
dependencies and offline checks. The subsequent 2C task authorizes its local
PostgreSQL container, roles and connectivity checks. The current task authorizes
2E's testing/failure cases after independent acceptance of 2D; 2F and production remain gated.
Historical 2C evidence is in the
[2C log](../../docs/engineering-log/MILESTONE_2C_BASELINE.md). Earlier verification is in the
[2B engineering log](../../docs/engineering-log/MILESTONE_2B_BASELINE.md), separately
from acceptance of this specification. Historical proposal wording is retained
below without changing the technical requirements or acceptance criteria.

## 1. Evidence, authority and scope (historical 2A observations)

The branch matched the task and the working tree was clean when inspected, at
commit `1ebe7e3`. The actual API/database/domain/test directories contain
placeholders, not implementations. The root has no Python project manifest,
lockfile, models, migrations, API modules, or runnable Compose configuration.
The existing foundation validator is available. Earlier local-tool observations
are historical evidence; dependency compatibility, Docker daemon availability,
and PostgreSQL connectivity have not been verified for this checkpoint.

The source/local setup retain the original foundation branch for their original
task. The current owner's feature-branch instruction takes precedence; no branch
switch or authoritative-document edit is needed for this proposal.

Milestone 2 should demonstrate a configurable FastAPI process, explicit HTTP
contracts, real PostgreSQL persistence, reviewed reversible schema changes, and
repeatable unit/integration tests. The proposed synthetic trip draft is an
engineering demonstration consistent with the future trips boundary; it does
not define the customer MVP (OPEN-15) or production trip ownership/schema.

Excluded: frontend/identity, working authentication or delegation, agents,
LangGraph checkpoints, MCP/tools, suppliers, inventory/search, bookings, payments,
refunds, accounting, notifications, cloud/production infrastructure, live data,
and running CI/CD. Keep the API/agent/background roles and all package boundaries.
Only the API role is developed in a later, separately authorized Milestone 2 task.

## 2. Proposed implementation ownership

Follow the import/build recommendation in ADR-0002. Paths below are future
implementation locations inside existing boundaries, not files created by 2A.

| Location | Proposed responsibility |
| --- | --- |
| `services/api/app/main.py` | Injectable application factory and router/error-handler registration |
| `services/api/app/lifespan.py` | Process resource creation/disposal; no migrations |
| `services/api/app/api/dependencies.py` | Request session dependency and explicit test overrides |
| `services/api/app/api/` | Operational probe routers, outside business API versioning |
| `services/api/app/api/v1/trips.py` | Trip-draft HTTP mapping and explicit transaction orchestration |
| `services/api/app/middleware/` | Server-generated request identifier and minimal sanitized request logging |
| `packages/shared/config.py` | Typed process/command-specific settings and secret redaction |
| `packages/shared/schemas/` | Explicit input/output/error contracts; no ORM response leakage |
| `packages/domain/trips/` | Minimal draft validation and narrow repository/data contracts; no FastAPI/SQLAlchemy imports |
| `database/` | Engine/session factory within the persistence boundary |
| `database/models/` | Declarative metadata and only the proposed draft model |
| `database/repositories/` | Parameterized create/get operations and ORM-to-data conversion; no commits |
| `database/migrations/` | Alembic configuration/environment/template/version assets |
| `tests/unit/`, `tests/contract/`, `tests/integration/` | Offline behavior/contracts, real persistence and migration verification |
| `tests/fixtures/` | Synthetic factories and guarded disposable-database setup |

Do not create a parallel application/service layer or a generic repository
framework. A small typed contract for the draft operations may live in the
existing trips package. The HTTP entry owns the use-case transaction; domain
logic validates, and the injected repository handles persistence. A future change
to that orchestration needs review rather than an unrecorded new layer.

## 3. Application lifecycle and configuration

### Startup, shutdown and dependency ownership

1. Importing packages is inert: no server, database connection, migration,
   environment-file discovery, or global Session creation.
2. The application factory validates explicitly supplied settings or process
   environment. Missing/invalid required configuration prevents startup with a
   sanitized diagnostic, not a development password or SQLite fallback.
3. Lifespan creates one engine/session factory per process and registers resources
   in app state. Engine construction does not establish connectivity evidence.
   Database outage with a syntactically valid configuration must not prevent the
   process from exposing liveness. Startup never creates or upgrades schema.
4. Shutdown disposes the engine and closes resources, including on startup failure
   after partial allocation. Offload blocking lifecycle work; a synchronous helper
   called from an async lifespan is not automatically offloaded.
5. A request obtains a new session, used sequentially for that request only.
   Always close it and rollback unfinished work; never send it to workers or
   concurrent tasks. Test overrides are per app/test and always restored.

This follows the framework's [lifespan mechanism](https://fastapi.tiangolo.com/advanced/events/)
and [concurrency distinction](https://fastapi.tiangolo.com/async/); the exact
factory/resource policy is this proposal's engineering recommendation.

### Proposed settings contract

| Setting / input | Required behavior |
| --- | --- |
| `APP_ENV` | Local or test only for Milestone 2; reject production mode rather than imply production configuration |
| `DATABASE_URL` | Required for the API; parsed secret DSN with explicit PostgreSQL/Psycopg dialect, host, database and credentials; no value committed or logged |
| `MIGRATION_DATABASE_URL` | Required only by migration tooling; DDL owner connection to the explicitly selected local database; not implicitly substituted for the API URL |
| `TEST_DATABASE_ADMIN_URL` | Required only by PostgreSQL test allocation; dedicated local test administration, never an application credential |
| `TEST_DATABASE_URL` | Run-specific generated test target; must pass the isolation checks below and must not equal the developer's database |
| Pool / driver limits | Explicit finite local settings: propose pool size 2, no overflow, pool wait 1 second, connection timeout 2 seconds, server statement timeout 1 second |
| Optional environment file | Only an explicitly selected ignored local file; process variables override file values; no mandatory `.env` |

The pool/time limits are proposed local failure-control settings, not production
sizing or performance commitments (OPEN-09/10). Reject negative/zero invalid
limits. Driver connect/server statement limits do not bound every possible
network stall; production deadlines/cancellation remain future engineering work.
Validate each command's own settings without requiring unrelated provider keys.
Use the [Pydantic settings facilities](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
without exposing their raw input/error representations in logs.

The proposed topology runs Python on the host and only PostgreSQL in a later
authorized local container. Bind HTTP and published PostgreSQL ports to loopback;
accept loopback database hosts in this local-only configuration. Port 8000 for
HTTP and 5432 for PostgreSQL are proposed configurable defaults, not assumptions
that they are free. Remote/containerized API topology requires a later review.

## 4. Minimum HTTP boundary

Only four routes are proposed. No list, update, delete, auth, search, booking,
approval, or payment endpoints are needed for this persistence proof.

| Method and path | Proposed result | Dependency / failure behavior |
| --- | --- | --- |
| `GET /health/live` | 200, JSON `{"status":"ok"}` | Process/lifespan only; never query the database |
| `GET /health/ready` | 200, JSON `{"status":"ready"}` | Fresh bounded probe verifies PostgreSQL connectivity and the exact supported Alembic head; otherwise 503 |
| `POST /api/v1/trips` | 201, complete trip-draft response; `Location` points to its GET route | Commit one synthetic draft before success; validation or storage errors return the defined error contract |
| `GET /api/v1/trips/{trip_id}` | 200, same trip-draft response | Read through a fresh request session; malformed UUID gives 422, absent UUID gives 404 |

Liveness can remain 200 during database outage. Readiness must acquire/release
its own connection, run `SELECT 1`, and compare the installed schema revision
with the supported single migration head. Missing schema/version table, old,
unknown or multiple heads, refused connection and pool/query failure all yield
503 with generic details. A reachable server alone is not sufficient. Probe
transactions/connections are closed after every result. Probe responses expose
no hostname, database name, credentials or internal revision identifiers.

During an intermediate offline-only 2B, explicitly mocked probe results may
test the contract; an unfinished/default probe must never falsely report ready.
The real readiness implementation becomes acceptable only with 2D evidence.

### Request and success contracts

- Create body is a JSON object with exactly one required field, `label`.
- `label` must be a strict string, trimmed by the API, with 1-120 Unicode code
  points after trimming. Missing, null, non-string, blank/whitespace-only,
  overlength and extra fields are rejected with 422. Repeat the nonblank/length
  invariant in the narrow domain entry for non-HTTP callers.
- Use synthetic labels such as `Synthetic trip alpha`; arbitrary free text can
  still contain sensitive data, so validation is not a privacy guarantee. Real
  customer/passenger text is out of scope and request bodies are not logged.
- Successful POST/GET bodies have exactly `id`, `label`, and `created_at`.
  `id` is a UUID string; `label` is the stored normalized value; `created_at` is
  an aware UTC ISO-8601 timestamp serialized with `Z`. No ORM internals or owner,
  traveller, offer, price, authorization or financial state is returned.
- POST sends `Location: /api/v1/trips/{id}`. Duplicate labels are allowed; a
  label is not an idempotency key or business-unique identifier.
- State explicitly in generated API documentation that these are local synthetic
  demonstrations without identity/ownership enforcement. Bind locally; disable
  CORS by default. Loopback binding is not a substitute for authentication.

### Errors and observability

Use one JSON error object with fields `error` and `request_id`. `error` contains
`code`, `message`, and `details`. `details` is a list of sanitized field-location
and reason-code objects, empty when inappropriate; never echo inputs, SQL,
connection strings, driver messages, Pydantic context values or stack traces.
Generate a server-side UUID request identifier and return it in `X-Request-ID`
on successful and error responses. Use explicit Pydantic response models and
document errors in OpenAPI; do not rely on automatic ORM serialization.

| Status | Error code | Contract |
| --- | --- | --- |
| 422 | `validation_error` | Invalid JSON/body/path; locations/reason codes only |
| 404 | `not_found` | Unknown route or missing draft; no ownership inference |
| 405 | `method_not_allowed` | Wrong HTTP method; preserve the framework's `Allow` header |
| 503 | `not_ready` | Readiness probe cannot establish the required database/schema state |
| 503 | `database_unavailable` | Draft operation cannot reach/use the database; no automatic POST retry |
| 500 | `internal_error` | Unexpected exception, response validation fault, or unmapped integrity/persistence failure |

There is no 409 uniqueness rule for labels. Constraint exceptions caused by an
internal defect are not misreported as client validation failures. A commit may
have succeeded before a connection loss: return a sanitized failure and never
claim that 503 guarantees no write occurred. Transaction reconciliation for real
commerce remains outside this milestone. Framework exception handlers support
customization; the envelope above is a proposed project contract.
[FastAPI error handling](https://fastapi.tiangolo.com/tutorial/handling-errors/).

Use minimal structured local logs: request ID, route template, method, status,
duration and sanitized error category. Never log bodies, DSNs or raw database
exception strings; avoid SQL echo. No external observability provider is selected.

## 5. Smallest useful persistence boundary

Recommend one application table, **`trip_drafts`**, plus Alembic's revision table.
The ORM entity is a minimal `TripDraft`, not an approved production trip schema.

| Column | Proposed PostgreSQL representation | Constraint / source |
| --- | --- | --- |
| `id` | UUID | Primary key, not null; application-generated UUID4; no extension required |
| `label` | VARCHAR(120) | Not null; named length check for 1-120 characters; domain/API additionally reject whitespace-only input |
| `created_at` | TIMESTAMP WITH TIME ZONE | Not null; server default `CURRENT_TIMESTAMP`; normalize API output to UTC |

Use named constraints through SQLAlchemy metadata. The UUID primary key supplies
the only required application index. No unique label index, foreign keys, enums,
JSON payloads, soft deletion, update timestamp, budget/currency fields, or sample
seed records are required. PostgreSQL timezone-aware timestamps represent instants
and are rendered according to session timezone; set UTC conventions explicitly.
[PostgreSQL date/time documentation](https://www.postgresql.org/docs/current/datatype-datetime.html).

Database responsibilities are durable insertion, retrieval and constraints;
repositories use bound parameters and do not implement transport or authorization.
The API's write context begins once, validates through the domain entry, flushes/
refreshes server-generated fields, creates explicit return data and commits before
201. Rollback on failure and always close the request session. Never expose a
partially failed Session to another request.

| Entity / alternative | Disposition and reason |
| --- | --- |
| One synthetic draft | Recommended: proves typed identity, timestamp, create/read and migration behavior within trips |
| Health-check-only table | Smaller domain commitment, but weaker demonstration of an actual request-to-record flow; viable owner alternative |
| Database-only repository test, no draft HTTP routes | Lowest exposed surface, but leaves the API/persistence request integration unproven; viable if owner narrows scope |
| Travellers, users, passports, preferences | Defer sensitive data and identity/ownership until relevant milestones/design approvals |
| Family invitations, delegation, approvals | Defer authority/expiry semantics (OPEN-02/16) |
| Offers, prices, bookings, payments, refunds, accounting | Defer supplier, financial and compensation assumptions (OPEN-03/04/05/08) |
| LangGraph state/checkpoints, retrieval, jobs | Defer distinct workflow/store responsibilities; do not put them in this table |

The table may need explicit evolution or replacement when authenticated trip
ownership is designed. Do not import synthetic data into production or interpret
this draft as resolving the customer MVP or retention/compliance requirements.

## 6. Local PostgreSQL and migration strategy

Propose a supported PostgreSQL 18 local major, with exact image tag/digest and
supported platform checked in 2C. This is a pending local recommendation, not an
RDS/version/region commitment. The [PostgreSQL documentation](https://www.postgresql.org/docs/current/datatype-datetime.html)
and [Psycopg support documentation](https://www.psycopg.org/psycopg3/docs/basic/install.html)
inform compatibility review; no image was pulled or tested in 2A.

After separate authorization, place minimal database-only Compose configuration
under the existing infrastructure boundary. Require Docker Desktop's Linux
engine/WSL prerequisites, available disk/port resources, loopback port binding,
ignored local secrets, deliberate volume ownership and a database health check.
A running container is not evidence of SQL readiness; Compose can use health
conditions, but the application must still handle database failures.
[Docker Compose startup guidance](https://docs.docker.com/compose/how-tos/startup-order/).

Keep a non-superuser API role limited to required DML/readiness reads; do not
give it role/database creation powers. Use a separate DDL/migration owner and
local test allocator. Role setup belongs to an authorized 2C task, with
schema-specific grants verified in 2D;
they are local isolation controls, not a production security approval. Never
publish the database outside loopback, use default shared credentials, or automate
volume removal against a developer's existing data.

Proposed migration configuration is `database/migrations/alembic.ini`, with
environment/template/revisions beside it. Read its DSN from command-specific
settings, use explicit model metadata and deterministic constraint naming, and
resolve script paths from configuration/package resources. Include necessary
assets in packaging; outside-checkout smoke tests must catch missing resources.
Keep one revision head; use descriptive revision messages and review generated
operations. Do not regenerate an already accepted/applied revision to hide drift.

The first upgrade creates only the draft table and its constraints/defaults;
Alembic manages its version metadata. The first downgrade removes the draft
table and returns the version state to base. It intentionally loses draft rows;
it is a reversible schema operation, not reversible customer data loss.
Run downgrade tests only in an explicitly allocated disposable database.

Upgrade/downgrade/upgrade must be exercised against PostgreSQL, including a
synthetic row before downgrade, verification that the table is absent at base,
and an empty correctly constrained table after re-upgrade. At head, inspect
schema/defaults/constraints and run `alembic check`; this detects certain metadata
drifts, not every possible schema defect. Review actual generated SQL and the
revision history separately. [Alembic autogeneration limitations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html).

## 7. Testing and isolation

### Tests without PostgreSQL

After dependencies are authorized/installed, offline tests cover settings
validation/redaction, factory/import behavior, lifespan resource cleanup, liveness,
input schemas and domain validation, HTTP errors/request identifiers/OpenAPI,
and readiness success/failure using explicitly injected probe doubles. Inject
narrow repository/session doubles for error mapping and transaction ordering;
never describe a double as a database integration test.

Use pytest with strict registered markers and importlib mode as proposed in the
ADR. Integration fixtures must be lazy: importing/collecting tests or selecting
offline tests must not inspect a live database, read its credentials or start a
container. Use a TestClient context manager to exercise lifespan.
[FastAPI lifespan tests](https://fastapi.tiangolo.com/advanced/testing-events/).

### Tests requiring a running local PostgreSQL container

1. Allocate a unique database named `travel_concierge_test_<run_id>`, separate
   from the developer database, with an allocator-controlled random identifier.
   Require an explicit local test-admin target; reject non-loopback hosts,
   non-test database names, the development DSN and any unallocated target.
2. Record ownership for that run and migrate the database to head using the real
   migration owner. Destructive cleanup may affect only the exact database that
   this runner allocated and still owns, never one inferred from a substring.
3. Ordinary sequential repository/API integration tests may use an outer
   connection transaction and per-request sessions bound with
   `join_transaction_mode="create_savepoint"`; close sessions and roll back the
   outer transaction after each test. Never use that connection concurrently.
   [SQLAlchemy external-transaction recipe](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites).
4. Run a separate committed round trip without the rollback override: POST,
   close the request, read the row through an independent connection/engine,
   dispose/recreate the app, and GET the same ID. This is the persistence proof.
5. Verify rollback using an injected test-only failure after flush but before
   commit; the row must be absent from an independent connection and a subsequent
   request must work. Also reject null/empty/overlength rows at database level.
6. Run migration round trips in a separate disposable database outside the
   rollback fixture. Check version state, schema and expected data loss.
7. Stop only an explicitly allocated test container or use controlled connection
   faults for outage tests; never stop a shared development database as test setup.
   Verify liveness 200 and readiness/data-route 503 with sanitized errors.
8. Repeat the suite twice with fresh run identifiers, in a different order, and
   confirm no leaked rows or connections. Use sequential DB tests by default.
   Parallel/concurrency tests need independent connections and per-worker targets;
   they cannot reuse the single-connection savepoint fixture.

Connection tests query the database identity and server version as well as
`SELECT 1`, proving that the intended PostgreSQL target is used. Store sanitized
evidence; no passwords or raw DSNs in reports. No SQLite substitute qualifies.
An explicitly requested DB test run with missing PostgreSQL must fail clearly,
not be silently skipped and reported as success. Default full verification at
2F requires both offline and real-PostgreSQL groups; a skipped group is incomplete.

## 8. Proposed checkpoints and objectively testable acceptance

The established checkpoint sequence is restored below, following the owner's
targeted review correction. Packaging and dependency management are prerequisites
at the beginning of 2B. Each checkpoint needs a separately authorized
implementation task. Tests accompany each implementation checkpoint; 2E
consolidates testing and failure cases, and 2F reviews the complete evidence and
pull-request handoff. These are accepted requirements, not completion claims.
Current 2B implementation and offline evidence are recorded in the
[2B baseline](../../docs/engineering-log/MILESTONE_2B_BASELINE.md).
2C-2E evidence is recorded separately in their logs. 2E is locally verified and
awaits independent review; 2F remains **planned / unverified**.

### 2B — FastAPI Application Foundation

**Packaging and dependency-management prerequisites — complete before API work;
no PostgreSQL container required:**

- **P1:** approved import mappings install editable and import from outside checkout without path changes.
- **P2:** a non-editable wheel imports the same implemented API/database/domain/shared package roots and excludes unrelated sources/secrets; define migration resource inclusion policy for the actual assets introduced in 2D.
- **P3:** metadata and reviewed lock reproduce the selected Python 3.11 environment; stale lock fails locked sync.
- **P4:** import is inert; no network/database use or secrets in artifacts. Record exact tool/dependency versions.

Package installation/build is a later authorized action, not performed in 2A.

**API acceptance — offline tests with explicit dependency doubles:**

- **B1:** factory rejects missing/malformed settings with redacted errors.
- **B2:** repeated TestClient lifespan runs allocate/dispose resources once per app.
- **B3:** liveness returns exact 200 body without a DB call.
- **B4:** explicit probe doubles yield the proposed 200/503 readiness bodies.
- **B5:** schema/error/request-ID/OpenAPI tests pass, including all invalid label/path cases and 404/405 handling. No placeholder store or fake ready default.

These mocked contracts do not verify real readiness; that requires the local
database from 2C and schema evidence from 2D.

### 2C — Local PostgreSQL Environment

**Offline preparation:** validate the existing local/test target guards,
loopback binding, secret handling and environment configuration from sections
3, 6 and 7. Confirm the exact image/platform, ports, volume ownership and
separate role setup before authorized container use.

**Acceptance requiring a running local PostgreSQL container:**

- **C1:** health-checked intended PostgreSQL accepts an actual query.

Use the database identity/server-version checks and `SELECT 1` specified in
section 7. This establishes connectivity, not an application schema or readiness
claim. Schema-specific grants and readiness metadata are verified in 2D.

### 2D — Database Contracts and Migrations

**Offline acceptance:**

- **D1:** migration history has one head and packaged assets/config resolve correctly. Validate protected local/test target selection without connecting.

**Acceptance requiring the local PostgreSQL container:**

- **D2:** upgrade from empty database creates only the proposed table/constraints/defaults and correct head.
- **D3:** downgrade to base removes that table; re-upgrade produces the expected empty schema; drift check succeeds.
- **D4:** API role cannot perform DDL/database creation and can read readiness metadata. No runtime auto-migration.
- **D5:** POST returns 201/Location and GET returns the exact stored fields.

Implement only the existing synthetic trip-draft contract and persistence flow
from sections 4-6. Downgrade evidence uses an allocated disposable database;
repeat migration rollback and persistence verification in the 2E test suite.
The independent-connection/recreated-app commit proof remains mandatory in E3.

### 2E — Testing and Failure Cases

**Offline acceptance:**

- **E1:** validation/domain/repository boundary and error contracts remain covered offline.
- **E2:** transaction-order spies show success only after commit and cleanup on exceptions.

**Acceptance requiring the local PostgreSQL container:**

- **E3:** independent connection and a recreated app see the committed row.
- **E4:** missing UUID returns 404, invalid input writes no row, SQL-like label text is stored literally, duplicate labels are permitted.
- **E5:** injected pre-commit failure and database constraints prove rollback/cleanup; next request succeeds.
- **E6:** outage, missing/old schema and pool/timeout faults make readiness fail; liveness remains independent.
- **E7:** controlled loopback connection-refusal readiness test returns 503 within a proposed five-second test allowance with configured finite limits; this is a local fault assertion, not a service SLO.
- **E8:** two fresh isolated runs, with the second reordered, leave no owned rows/connections behind.

The complete offline, integration and migration suites from section 7 are
required here, including upgrade/downgrade/re-upgrade and drift checks from D3.
The real commit proof must use an independent connection without the rollback
override; a savepoint or a test double cannot substitute for that evidence.

### 2F — Verification and Pull Request

**Offline review acceptance:**

- **F1:** no live data/secrets/production configuration or excluded endpoints.
- **F2:** all offline tests pass; no new unapproved imports/layers; exact check commands/counts/limitations recorded.

**Review acceptance requiring completed PostgreSQL test evidence:**

- **F3:** complete offline/integration/migration results and downgrade data-loss evidence are reviewed before declaring Milestone 2 verified.

Prepare the reviewable diff, scope summary, acceptance-criteria results, exact
commands, limitations and pull-request description for the completed checkpoints.
Commit, push and pull-request creation require separate explicit authorization;
this correction neither performs nor authorizes them. Re-run the applicable
foundation/static checks and report the final Git status as part of that handoff.

### Coverage of the previous draft's acceptance criteria

The mapping preserves all 26 original criteria. Identifiers are reassigned to
their restored checkpoints; the technical requirements are retained.

| Previous draft | Restored location |
| --- | --- |
| B1-B4 | 2B prerequisites P1-P4 |
| C1-C5 | 2B API acceptance B1-B5 |
| D1 | 2D D1 |
| D2 | 2C C1 |
| D3-D5 | 2D D2-D4 |
| E1-E2 | 2E E1-E2 |
| E3 | 2D D5 |
| E4-E6 | 2E E3-E5 |
| F1-F2 | 2F F1-F2 |
| F3-F5 | 2E E6-E8 |
| F6 | 2F F3 |

For a connection loss during commit, test sanitized failure and absence of an
automatic retry; do not assert rollback of a transaction whose outcome is unknown.
No Milestone 2 success establishes production readiness or supplier capability.

### Proposed future verification commands — not executed in 2A

After approval, installation and explicit local container authorization:

```text
uv lock --check
uv run --locked pytest --strict-markers --import-mode=importlib -m "not integration and not migration"
uv run --locked pytest --strict-markers --import-mode=importlib -m integration
uv run --locked pytest --strict-markers --import-mode=importlib -m migration
uv run --locked alembic -c database/migrations/alembic.ini heads
uv run --locked alembic -c database/migrations/alembic.ini upgrade head
uv run --locked alembic -c database/migrations/alembic.ini check
uv run --locked alembic -c database/migrations/alembic.ini downgrade base
uv run --locked alembic -c database/migrations/alembic.ini upgrade head
```

Migration commands above must target only the explicitly allocated disposable
test database when downgrading. They are a reviewable command plan, not runnable
setup delivered here. Wheel/editable smoke checks must additionally run in fresh
environments outside the checkout; a root-directory import alone does not pass.

## 9. Risk register and unresolved review points

| Risk / assumption | Consequence | Required mitigation or evidence |
| --- | --- | --- |
| No dependency graph resolved | Possible FastAPI/Pydantic/Starlette/HTTPX/AnyIO or Python support conflict | 2B resolver/build smoke checks; exact stable pins and tool version; no asserted conflict or compatibility result yet |
| Four mapped import roots | Editable installs may hide missing wheel packages/resources | Outside-checkout editable and wheel checks before API work; amend proposal if unsupported, not silent relocation |
| Binary driver/platform support | Missing wheel, bundled-library or native toolchain concerns | Check actual Windows/Python and later deployment target; production packaging remains pending |
| Blocking DB work / finite pools | Event-loop blocking or resource exhaustion | Synchronous routes, explicit lifecycle offloading, session cleanup and failure tests; no performance claim |
| A one-table draft is only an engineering assumption | Future ownership/customer trip design may require migration/replacement | Owner acceptance of this narrow demo; preserve OPEN-02/15/16; synthetic local data only |
| No authentication | Any permitted local caller could create/read demo records | Loopback-only service, no real data, no exposure/deployment; identity remains a later milestone |
| Arbitrary labels and validation errors | Sensitive input can reach logs or response details | Synthetic inputs, explicit error projection, no body/SQL/DSN logging; validation is not data classification |
| Automatic migrations or wrong test URL | Unintended/destructive schema changes | No startup migration; separate credentials, exact owned test targets, destructive-action guards and inspected SQL |
| Downgrade / autogeneration limitations | Data loss or silently missed schema differences | Disposable round trips, explicit schema assertions, reviewed revisions and drift checks |
| Savepoint-only test evidence | False impression of real commits; fixture bleed with parallelism | Independent committed read/app recreation; separate migration fixture; sequential default |
| Docker CLI present but engine unavailable; ports/volumes/version differ | Container cannot start or wrong storage target used | Later authorized engine check, exact image/digest and volume layout review; no current Docker availability claim |
| Unknown outcome at commit / network stalls | Duplicate writes on retry or hung workers | No automatic write retry; document uncertainty; bound controlled local cases and review full network deadlines later |
| Dependency/schema/publication status mistaken for production approval | Scope or security boundary violated | Preserve all 17 open items and readiness vocabulary; no live operations or provider choices |

The owner accepted the ADR defaults, bounded synthetic schema/API, local limits,
isolation model and checkpoint criteria on 2026-11-10. OPEN-14's Python
API/database portion is decided for Milestone 2; unrelated packaging concerns
keep OPEN-14 open. The other 16 decisions remain untouched. Acceptance neither
implements later checkpoints nor grants production/financial authorization.

## 10. Review handoff and historical 2A verification limits

The following describes the original design-only checkpoint. Current 2B scope,
actual test results and limitations are recorded in the linked engineering log;
later checkpoints still require separate authorization.

Only this draft and ADR-0002 are deliverables. Existing authoritative documents,
code, configuration, lockfiles and directories are unchanged. In 2A use the
existing foundation validator, validate local Markdown targets, run
`git diff --check` and inspect `git status --short --untracked-files=all`.
Review new files explicitly because ordinary Git diff excludes untracked files.

Technical sources linked here and in the ADR are primary documentation consulted
for design, not a compatibility experiment or benchmark. All application,
dependency, container, migration and PostgreSQL acceptance results remain
unverified. Stop for independent review; approval of the foundation alone does
not authorize implementation of this proposal.
