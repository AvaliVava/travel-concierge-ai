# Milestone 2B implementation baseline

Recorded: 2026-11-16. Owner design approval date: **2026-11-10**.

Authority: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[accepted ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md),
and the [accepted implementation specification](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md).

The owner explicitly approved ADR-0002 and the revised Milestone 2 implementation
specification on November 10, 2026, accepting the initial Python API/database
engineering conventions and bounded implementation direction. This task authorizes
checkpoint 2B only, including dependencies and offline checks. Other checkpoints,
production operations and financial actions are not authorized.

OPEN-14's Python API/database portion is decided for Milestone 2. Frontend,
worker and other packaging concerns remain unresolved; OPEN-14 stays open.
The other 16 decisions retain their existing identifiers and dispositions.

## Scope and current evidence

Implemented: mapped Python packaging and lockfile; injectable FastAPI factory;
typed/redacted local/test settings; lazy database resource lifetime; request IDs;
safe errors and local request logs; liveness; fail-closed readiness interface;
explicit data schemas and deterministic offline tests. No persistent draft route,
model, migration, PostgreSQL container, authentication or external integration is
implemented. Readiness succeeds only under explicitly injected test probes;
the installed application's default remains 503.

The original virtual environment was used only to locate Python/create separate
environments; installs target ignored checkpoint directories. The initial
workspace already contained the two untracked design documents. There was no
branch switch, commit, push or PR. Final commands, counts, versions and the
file-change inventory follow.

The first offline run exposed a fixture blocking Windows' internal asyncio
socketpair wakeup; the fixture now allows only that stdlib operation while
denying application connections and DNS. The corrected suite passed 67 tests.
Starlette emits one visible HTTPX deprecation warning; HTTPX2 has not been added
because it is outside the accepted dependency choice for this checkpoint.

## Verification environment and exact versions

Verified on Windows AMD64, PowerShell, CPython **3.11.9**. Tool bootstrap:
**uv 0.13.8** (`3d97a6aad`, 2026-11-12), **pip 24.0** in the separate
tools environment; build backend **setuptools 84.2.1**. Python compatibility is
restricted to 3.11 for this checkpoint. No compatibility on other Python
versions, operating systems or production images is claimed.

The installed editable environment has the following 34 distributions (33
dependencies plus this project). Metadata was inspected with isolated Python;
all resolved versions are stable, with no development/prerelease versions.
The full reproducible dependency graph and artifact hashes are in
[uv.lock](../../uv.lock); ranges and explicit package mappings are in
[pyproject.toml](../../pyproject.toml).

| Distribution | Exact installed version |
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

OpenTelemetry API is a transitive dependency; no provider, exporter or external
telemetry integration is configured. Psycopg binary support was verified by
installation/import on this Windows interpreter, not by a server connection.

## Executed commands and results

Commands below ran from the repository root unless the outside directory is
explicitly selected. Every command succeeded with exit 0 except the expected
stale-lock rejection and the corrected initial verification attempts noted below.
All environments, caches, reports and wheel outputs are ignored local artifacts.

Tool bootstrap and initial dependency resolution:

```powershell
& .\.venv\Scripts\python.exe -m venv tmp/milestone-2b/tools
& .\tmp\milestone-2b\tools\Scripts\python.exe -m pip install uv==0.13.8 setuptools==84.2.1
$uvExecutable = Join-Path (Get-Location).Path 'tmp\milestone-2b\tools\Scripts\uv.exe'
$env:UV_PROJECT_ENVIRONMENT = Join-Path (Get-Location).Path 'tmp\milestone-2b\editable'
$env:UV_PYTHON_DOWNLOADS = 'never'
$env:UV_CACHE_DIR = Join-Path (Get-Location).Path 'tmp\milestone-2b\cache'
& $uvExecutable lock --python '.venv/Scripts/python.exe'
& $uvExecutable sync --locked --python '.venv/Scripts/python.exe'
```

The tools and editable directories were absent before creation. Resolution
selected 34 packages and locked sync installed them in the isolated editable
environment. An initial mapped-package wheel was built before API modules.
The final physical outside-checkout gates below verify the completed artifact;
earlier bootstrap imports from an ignored directory inside the checkout are
not counted as outside-checkout evidence.

Final test/build/check commands:

```powershell
$env:UV_CACHE_DIR = 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-7CC3n3/milestone-2b-uv-cache'
& $uvExecutable lock --check
& $uvExecutable run --locked pytest -q --tb=short --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-7CC3n3/milestone-2b-pytest' --junitxml tmp/milestone-2b/offline-tests.xml
& $uvExecutable build --wheel --out-dir tmp/milestone-2b/dist
& $uvExecutable export --locked --no-dev --no-emit-project --format requirements-txt --output-file tmp/milestone-2b/runtime-requirements.txt
& .\.venv\Scripts\python.exe -m venv tmp/milestone-2b/wheel
& $uvExecutable pip sync --python tmp/milestone-2b/wheel/Scripts/python.exe tmp/milestone-2b/runtime-requirements.txt
& $uvExecutable pip install --python tmp/milestone-2b/wheel/Scripts/python.exe --no-deps --reinstall tmp/milestone-2b/dist/travel_concierge_backend-0.1.0-py3-none-any.whl
& $uvExecutable pip check --python tmp/milestone-2b/editable/Scripts/python.exe
& $uvExecutable pip check --python tmp/milestone-2b/wheel/Scripts/python.exe
```

Results:

- Final full offline run: **67 passed, 1 warning in 2.02s**, exit 0; no skipped
  tests. Coverage includes construction/settings and redaction, repeat lifespan,
  default/injected readiness, liveness, request IDs, 404/405, invalid JSON/body/
  path schemas, response failures, sanitized logs, session cleanup and imports.
- The single warning is Starlette's HTTPX TestClient deprecation recommendation
  for HTTPX2. It is visible and not filtered. No HTTPX2 dependency was introduced.
- Lock check: 34 packages, exit 0. Editable installation remains in the selected
  isolated project environment. Dependency checks report **34 editable** and
  **24 wheel** distributions compatible, both exit 0.
- Final wheel: `travel_concierge_backend-0.1.0-py3-none-any.whl`, **23 entries**:
  19 Python source modules under exactly four roots and four metadata entries.
  All seven implemented regular packages are present; no placeholder, test,
  environment, cache, infrastructure or unrelated component is packaged.
- Wheel SHA256: `6B039F70B9CF444FEC59E34D8967897F37F42736CF9766A967C900F042D2B619`.
  Future 2D migration resource patterns are explicit; actual assets are absent
  and their later installed-resource behavior remains unverified.

The runtime export and wheel environment were created for the earlier bootstrap
wheel and retained for the final wheel reinstall; the commands above group
verification by purpose. The final build uses an external cache to avoid uv's
warning about an in-source cache. Artifact inspection confirms no cache payload.

Installed-package checks ran from a physically separate directory with isolated
Python, excluding current-directory and PYTHONPATH shortcuts:

```powershell
Push-Location -LiteralPath 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-7CC3n3/milestone-2b-outside'
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/editable/Scripts/python.exe' -I 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --smoke
& 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/wheel/Scripts/python.exe' -I 'C:/Users/VaVa/Desktop/travel-concierge-ai/automation/validation/verify_python_package.py' --wheel 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/dist/travel_concierge_backend-0.1.0-py3-none-any.whl' --require-wheel-install --smoke
Pop-Location
```

Both exited 0: **19 imported modules**, **0 application configuration reads**,
**0 network operations**, **0 database resource construction at import**.
Import-time thread starts are also prohibited. Each runtime smoke check observed
startup, liveness **200**, readiness **503**, and cleanup. The wheel gate
additionally proves imports resolve inside that environment's site-packages.
The wheel environment contains only runtime requirements plus the installed
project; the verifier requires no test-client dependency. Smoke checks are
in-process ASGI checks, not a listening Uvicorn server or database integration.

Stale-lock negative check, in an ignored scratch copy of metadata and lock:
only the AnyIO lower bound changed from 4.4 to 4.5; the real project was untouched.

```powershell
$env:UV_PROJECT_ENVIRONMENT = Join-Path (Get-Location).Path 'tmp/milestone-2b/stale-lock/environment'
& $uvExecutable sync --locked --dry-run --project tmp/milestone-2b/stale-lock --python 'C:/Users/VaVa/Desktop/travel-concierge-ai/.venv/Scripts/python.exe'
```

Expected **exit 1**: lock needs updating but `--locked` was provided. The copied
lock's SHA256 stayed unchanged and no environment was created. This proves
refusal to accept stale metadata; the dry run installed nothing. The project
environment variable was restored to the editable path for subsequent tests.

## Acceptance and source preservation

| Checkpoint 2B criterion | Observed evidence / limit |
| --- | --- |
| P1 | Editable installation and isolated outside-checkout imports pass |
| P2 | Final wheel install, four roots, seven packages and payload checks pass; future resource policy declared |
| P3 | Locked install/check passes on Python 3.11.9; stale-lock negative check fails as required |
| P4 | Inert module imports and wheel content verified; exact versions recorded above |
| B1 | Missing/invalid local settings rejected with sanitized factory diagnostics |
| B2 | Repeated lifespans create/dispose resources once per run; partial factory and shutdown failures covered |
| B3 | Liveness exact body is independent of database/probe access |
| B4 | Default fails closed; injected literal-boolean probes cover success, false, exception and invalid result |
| B5 | Schema/OpenAPI/error/request-ID contracts covered offline; synthetic test-only routes are never included in the application |

A scratch audit compared current Git-visible paths/hashes with the pre-task
snapshot, original design text and committed limitation rows:

```powershell
& .\tmp\milestone-2b\editable\Scripts\python.exe -I tmp/milestone-2b/audit_checkpoint.py
```

It confirmed all **26 acceptance criteria**, their identifiers, and the original
**2B-2F headings/sequence** are unchanged. All **17 OPEN identifiers** remain;
the **other 16 limitation rows are byte-for-byte unchanged**. OPEN-14 alone has
the authorized partial decision. The complete Foundation Specification is
byte-for-byte unchanged: SHA256
`587A67264E5DE587A2E74CD382101F68E15D4C400E70B49F9EAD0CD879EC1AC6`.

Branch remains `feat/milestone-2-api-database`; HEAD remains
`1ebe7e308dc904bc8e32db06beb5db40b3e803cf`. The original environment's interpreter and
configuration hashes and its two installed distribution/version pairs match
the pre-task snapshot. No install targeted that environment. The audit also
checks changed/new files for trailing whitespace and conflict markers.

## Foundation/static verification

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git check-ignore -v .env .venv/ tmp/ uv.lock
git diff --check
git status --short --untracked-files=all
```

Foundation validator: **PASS**, exit 0; **143 blueprint directories**, **9 required
documents**, **313 local Markdown links**, **25 ignore protections**, empty
environment placeholders, and **150 Git-visible files** scanned against six
credential-pattern groups. No credential candidates were reported.
`git diff --check`: exit 0, no output. Expanded Git status: exit 0,
**12 tracked modifications and 30 untracked paths**, no staged files/deletions.
The inventory below identifies every status path.
Ignore checks confirm local environments, environment files and scratch outputs
are protected, while the lockfile is Git-visible. Credential-pattern coverage
is limited and no production-security assurance is inferred.

## Complete file-change inventory

Relative to the pre-task workspace: **14 modified existing files, 28 created,
0 deleted** (42 changed paths). Relative to Git HEAD: 12 tracked modifications
and 30 untracked paths; the ADR and implementation spec were already untracked
at task start and are counted as modifications above. No file was staged.
Unchanged placeholder files and ignored environments/builds are not source
changes.

| Task action | File |
| --- | --- |
| Modified | [.env.example](../../.env.example) |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/README.md](../../automation/README.md) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../../docs/architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/decisions/ADR-0001-monorepo-architecture.md](../../docs/decisions/ADR-0001-monorepo-architecture.md) |
| Modified (pre-existing untracked draft) | [docs/decisions/ADR-0002-python-api-database-conventions.md](../../docs/decisions/ADR-0002-python-api-database-conventions.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../../docs/development/LOCAL_SETUP.md) |
| Modified | [docs/engineering-log/FOUNDATION_BASELINE.md](../../docs/engineering-log/FOUNDATION_BASELINE.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../../docs/limitations/KNOWN_LIMITATIONS.md) |
| Modified | [docs/product-requirements/PROBLEM_STATEMENT.md](../../docs/product-requirements/PROBLEM_STATEMENT.md) |
| Modified (pre-existing untracked draft) | [specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md](../../specs/features/MILESTONE_2_API_DATABASE_IMPLEMENTATION_SPEC_DRAFT.md) |
| Modified | [specs/features/README.md](../../specs/features/README.md) |
| Created | [automation/validation/verify_python_package.py](../../automation/validation/verify_python_package.py) |
| Created | [database/__init__.py](../../database/__init__.py) |
| Created | [database/session.py](../../database/session.py) |
| Created | [docs/engineering-log/MILESTONE_2B_BASELINE.md](../../docs/engineering-log/MILESTONE_2B_BASELINE.md) |
| Created | [packages/domain/__init__.py](../../packages/domain/__init__.py) |
| Created | [packages/shared/__init__.py](../../packages/shared/__init__.py) |
| Created | [packages/shared/config.py](../../packages/shared/config.py) |
| Created | [packages/shared/exceptions.py](../../packages/shared/exceptions.py) |
| Created | [packages/shared/schemas/__init__.py](../../packages/shared/schemas/__init__.py) |
| Created | [packages/shared/schemas/errors.py](../../packages/shared/schemas/errors.py) |
| Created | [packages/shared/schemas/health.py](../../packages/shared/schemas/health.py) |
| Created | [packages/shared/schemas/trips.py](../../packages/shared/schemas/trips.py) |
| Created | [pyproject.toml](../../pyproject.toml) |
| Created | [services/api/app/__init__.py](../../services/api/app/__init__.py) |
| Created | [services/api/app/api/__init__.py](../../services/api/app/api/__init__.py) |
| Created | [services/api/app/api/dependencies.py](../../services/api/app/api/dependencies.py) |
| Created | [services/api/app/api/health.py](../../services/api/app/api/health.py) |
| Created | [services/api/app/lifespan.py](../../services/api/app/lifespan.py) |
| Created | [services/api/app/main.py](../../services/api/app/main.py) |
| Created | [services/api/app/middleware/__init__.py](../../services/api/app/middleware/__init__.py) |
| Created | [services/api/app/middleware/errors.py](../../services/api/app/middleware/errors.py) |
| Created | [services/api/app/middleware/request_context.py](../../services/api/app/middleware/request_context.py) |
| Created | [tests/conftest.py](../../tests/conftest.py) |
| Created | [tests/contract/test_api.py](../../tests/contract/test_api.py) |
| Created | [tests/unit/test_configuration.py](../../tests/unit/test_configuration.py) |
| Created | [tests/unit/test_imports.py](../../tests/unit/test_imports.py) |
| Created | [tests/unit/test_lifecycle.py](../../tests/unit/test_lifecycle.py) |
| Created | [uv.lock](../../uv.lock) |

The local setup guide describes the isolated workflow, optional explicit
configuration and loopback-only Uvicorn command with access logging disabled.
Other existing documentation changes are limited to approval, status and
necessary decision/evidence references. No architecture boundaries were moved.

## Outstanding limitations and review handoff

Checkpoint 2B is implemented with scoped offline evidence and awaits independent
review. Milestone 2 as a whole remains incomplete. Real PostgreSQL readiness,
roles, persistence, models, migration resources/upgrade/downgrade, independent
connection commit proofs, transaction-failure integration tests, container
configuration and infrastructure sizing remain pending at 2C-2F. There is no
SQLite/in-memory persistence substitute or default successful readiness probe.

No authentication, agents, supplier/paid API calls, booking, payment, refund,
approval logic, cloud resource or production setting was added. No container or
database was started. No commit, push, PR or branch change occurred. OPEN-14
remains open for the frontend/worker and other packaging scope; the other
16 decisions remain open. No capability is production-ready.

Initial verification issues were confined to the Windows socketpair test fixture,
an overly broad wheel-location assertion (corrected to require installed
site-packages), and a snapshot comparison that initially included newly generated
root egg-info through the current working directory (corrected to isolated
Python). The owner's packages were unchanged. The first offline run had 31
fixture failures and 34 passes; after correction the suite passed 65, then the
two installation/network-guard cases brought it to the final 67 passes.

The required implementation scope and technical contracts are preserved. The
physical outside-checkout gate was finalized after API implementation rather
than counting the earlier in-checkout bootstrap proof as sufficient; this is
a verification sequencing deviation, now covered by both final installed-package
checks. No later checkpoint implementation is authorized by these results.
