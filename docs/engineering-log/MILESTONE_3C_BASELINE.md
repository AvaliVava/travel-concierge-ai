# Milestone 3C: static frontend foundation

Recorded: 2026-12-05. Status: **implemented and locally verified within 3C;
awaiting independent review**. Nothing is production-ready.

Authority: the complete [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0001](../decisions/ADR-0001-monorepo-architecture.md),
[ADR-0002](../decisions/ADR-0002-python-api-database-conventions.md), and the
owner's explicit approval of the bounded 3B report/addendum and authorization of
3C only. No identity, database or later-checkpoint operation is authorized.

## Initial state and preservation

Verified repository origin `https://github.com/AvaliVava/travel-concierge-ai.git`,
clean `main`, HEAD `395b1d972813ea949c5dd4fd4f6a1d61577b4919`, empty index and
no conflicts. The requested feature branch did not exist locally or in the
available remote-tracking refs. Created `feat/milestone-3-frontend-identity`
without changing HEAD. All 182 original Git-visible files were hashed before
implementation; aggregate SHA-256
`73255cda74663cfd1ac6c966eea3c1953aca0daee8193762ceb655b36bcba720`.
The owner's original virtual environment also has a recorded 1,497-file digest.
Local preflight detail is retained under ignored `tmp/milestone-3c/`.

Milestone 2 is merged through PR #2, per owner authorization and the baseline
merge commit. Its reports and original migration/specification are historical
evidence and are not rewritten. Prior 194-offline/28-live results belong to 2F,
not automatically to this checkpoint. Its stale-lock diagnostics remain inconclusive.

## Failures diagnosed during implementation

1. Installed Node 26.13.0 predates the November security patch. Use an isolated
   official Node 26.14.0 Windows x64 ZIP, SHA-256
   `3a86e25cddbf8d669289f91130c59ba6b0d4a0f4726a5a1d85f26ea50806920c`,
   verified against the official HTTPS SHASUMS256 file. Bundled npm is 11.21.3.
   The global Node/npm installation remains unchanged.
2. Initial npm resolution refused TypeScript 6.0.3 because openapi-typescript
   7.13.0 requires TypeScript 5.x. Pin 5.9.3, within Next.js and generator peer
   ranges. No force/legacy-peer-deps override or architecture change.
3. Fresh offline uv sync lacked cached wheels, including Psycopg binary. A
   subsequent authorized online locked sync populated only the new checkpoint
   environment; neither dependencies nor the existing Python lock changed.
4. Initial focused exporter tests: **3 passed, 1 failed**. Failing case:
   `test_export_never_reads_database_configuration_or_constructs_engine`.
   Root cause: the existing factory revalidates the supplied Settings instance;
   BaseSettings can inspect inherited environment even when settings were
   explicitly constructed. Correct only the new standalone exporter to provide
   an empty process-local environment during factory construction, restoring it
   immediately. Do not alter the accepted API factory or weaken the guard test.
   Affected source: [export_openapi.py](../../automation/codegen/export_openapi.py).

5. Initial install passed its registry audit but warned ESLint 9.39.5 is no
   longer supported. Replace the stock lint bundle's ESLint-9-only peer chain
   with supported ESLint 10.16.0, typescript-eslint 8.74.0 and the explicit
   Next.js 16.5.0 core-web-vitals plugin. No peer-check bypass. Semantic checks
   remain covered by component/browser checks, not a claimed full WCAG audit.

   The first updated install retained an unused hoisted ESLint 9 peer; ordinary
   `npm dedupe --ignore-scripts` removed it without overrides. Final lock has only
   ESLint 10.16.0. Final offline locked install has no deprecation warning.
6. Wheel-only offline dependency installation lacked Alembic resolver metadata.
   Online hash-checked installation of the unchanged exact requirements passed.
   This was environment preparation, not an application/offline-test dependency
   on network access. No old environment or lock was changed.
7. The first browser-tool smoke snippet completed route/keyboard checks but its
   final request filter referenced `URL` outside the browser realm. The tool
   sandbox has no such global. Move that filter into `page.evaluate`; the full
   corrected check passed without application changes. The deliberate unknown
   page yields an expected browser-console 404; no uncaught page errors occurred.

## Implemented scope

- One private npm workspace, only `apps/web`; a root lock, exact direct pins,
  supported private Node/npm runtime and strict TypeScript. No Nx/Turborepo/pnpm.
- Shared semantic layout, navigation, responsive CSS and home/dashboard, draft
  list/new/detail and account shells. Creation is disabled without a form;
  no user, trip count or record is fabricated. The dynamic detail segment is
  server-rendered presentation only, with no identifier validation or lookup.
- Empty/unavailable/loading/not-found presentation; no authentication, sessions,
  middleware, forwarding, HTTP client, database use or business operation.
- Offline exporter and deterministic TypeScript declarations of the existing
  four Milestone 2 OpenAPI paths, not a new API contract/client.
- Fifth explicit Python root `travel_concierge_security`, with only a docstring
  initializer. Existing four roots and all backend behavior/dependencies remain
  unchanged. The package verifier deliberately includes the new root.
- Minimal current-status reconciliation and a dated owner decision record.
  Historical 2B-2F reports, Foundation Specification, Milestone 2 specification,
  ADR-0001/0002 and every migration/model stay byte-identical.

## Versions and compatibility evidence

Node **26.14.0**, bundled npm **11.21.3**, Next.js **16.5.0**, React/React DOM
**19.3.1**, TypeScript **5.9.3**, ESLint **10.16.0**, typescript-eslint **8.74.0**,
Vitest **5.1.2**, Vite **8.4.1**, jsdom **31.0.1**, openapi-typescript **7.13.0**.
All other direct pins and peer-range rationale are recorded in
[frontend setup](../development/FRONTEND_SETUP.md) and the
[application manifest](../../apps/web/package.json). Transitive versions and
integrity hashes are in the [root npm lock](../../package-lock.json).

CPython **3.11.9**, uv **0.13.8**, setuptools **84.2.1**. Python's 34 editable
and 24 wheel distributions match the existing lock; no Python dependency changed
and no authentication library was installed. Only Windows AMD64 was verified.

## Exact setup and verification commands

Commands ran from the repository root unless stated otherwise. All commands in
the successful tables below exited **0**. Failures are recorded above, not hidden.
The verified Node ZIP and checksum are retained only in ignored checkpoint files.

```powershell
$nodeDirectory = (Resolve-Path 'tmp/milestone-3c/node-v26.14.0-win-x64').Path
$npmExecutable = Join-Path $nodeDirectory 'npm.cmd'
$uvExecutable = (Resolve-Path 'tmp/milestone-2b/tools/Scripts/uv.exe').Path
$env:PATH = $nodeDirectory + ';' + $env:PATH
$env:NEXT_TELEMETRY_DISABLED = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:UV_PROJECT_ENVIRONMENT = Join-Path (Get-Location).Path 'tmp/milestone-3c/editable'
& $uvExecutable sync --locked --python .\tmp\milestone-2b\editable\Scripts\python.exe
& $npmExecutable install --ignore-scripts
& $npmExecutable dedupe --ignore-scripts
& $npmExecutable ci --ignore-scripts --offline --no-audit
& $npmExecutable audit --json
& $npmExecutable run typecheck
& $npmExecutable run lint
& $npmExecutable run test --workspace @travel-concierge/web -- --reporter=default --reporter=junit --outputFile=../../tmp/milestone-3c/component-tests-final.xml
& $npmExecutable run build
```

The final build also removed database URL variables from its process environment
and injected a synthetic private build canary. No local frontend environment file
was present. The canary was absent from the inspected output; its value is not
reproduced here. Install commands access registries; tests and builds require no
application service. The final locked install used only cached package artifacts.

| Verification | Actual result |
| --- | --- |
| Final locked npm install | 256 installed packages; unchanged lock SHA-256 `13a284bb6031bf39471f28925f1d9e3db8d7a9a457ec5e061030bf49f142e5d9` |
| Dependency health | npm dependency tree valid; final registry audit: zero info/low/moderate/high/critical advisories |
| Strict type checking | `next typegen` and `tsc --noEmit` pass; explicit `allowJs: false` |
| Lint | ESLint 10 and Next.js core-web-vitals/TypeScript rules pass, zero lint warnings |
| Component suite | **16 passed**, one file, **1.41s**; no failures/skips; fetch/XHR/WebSocket prohibited |
| Production build | Successful Next.js build, route generation and type checks; no API/identity/database service required |
| Browser smoke | Six routes at **1280x900** and **390x844**: **12 successful route/viewport checks**, no horizontal overflow |
| Browser boundaries | Keyboard skip-to-main and navigation journey pass; input/button disabled, no form; unknown page 404; **152 GET requests**, zero off-origin/business-API requests, zero uncaught page errors |
| Generated assets | **224 text assets**, four credential-pattern groups and synthetic private-canary check: zero potential hits; limited scan, not a security guarantee |

The browser snippet ran through the integrated Playwright tool, not a newly
installed browser dependency. Exact snippet/output are retained under ignored
`tmp/milestone-3c/browser-smoke-code.txt` and `browser-smoke-output.txt`.
The preview used the previously unused IPv4 loopback port 3173:

```powershell
& $npmExecutable run start -- --port 3173
```

The owned foreground process was stopped with Ctrl+C. A subsequent connection
check confirmed port 3173 closed. No unrelated service was stopped.

### Python offline and packaging

```powershell
& .\tmp\milestone-3c\editable\Scripts\python.exe -B -m pytest -q --basetemp 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-uZnKpo/milestone-3c/offline-tests-1' --junitxml tmp/milestone-3c/offline-tests.xml
& $uvExecutable lock --check --offline
& $uvExecutable pip check --python tmp/milestone-3c/editable/Scripts/python.exe
& $uvExecutable build --wheel --offline --no-build-isolation --python tmp/milestone-3c/editable/Scripts/python.exe --out-dir tmp/milestone-3c/dist
& $uvExecutable export --locked --offline --no-dev --no-emit-project --format requirements-txt --output-file tmp/milestone-3c/runtime-requirements.txt
& $uvExecutable venv --python .\tmp\milestone-2b\editable\Scripts\python.exe tmp/milestone-3c/wheel
& $uvExecutable pip sync --python tmp/milestone-3c/wheel/Scripts/python.exe --require-hashes tmp/milestone-3c/runtime-requirements.txt
& $uvExecutable pip install --offline --python tmp/milestone-3c/wheel/Scripts/python.exe --no-deps tmp/milestone-3c/dist/travel_concierge_backend-0.1.0-py3-none-any.whl
& $uvExecutable pip check --python tmp/milestone-3c/wheel/Scripts/python.exe
```

Offline result: **198 passed**, **one existing HTTPX/Starlette deprecation
warning**, **27.44s**, zero failures/skips. This includes the unchanged 194
Milestone 2 cases plus four schema-export cases. No live suite was run.
Build warnings that byte-compilation was disabled are intentional from the
no-bytecode environment; they do not indicate missing source/assets.

From outside the checkout, at
`C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-uZnKpo/milestone-3c`:

```powershell
$repoDirectory = 'C:/Users/VaVa/Desktop/travel-concierge-ai'
& "$repoDirectory/tmp/milestone-3c/editable/Scripts/python.exe" -I -B "$repoDirectory/automation/validation/verify_python_package.py" --wheel "$repoDirectory/tmp/milestone-3c/dist/travel_concierge_backend-0.1.0-py3-none-any.whl" --smoke
& "$repoDirectory/tmp/milestone-3c/wheel/Scripts/python.exe" -I -B "$repoDirectory/automation/validation/verify_python_package.py" --wheel "$repoDirectory/tmp/milestone-3c/dist/travel_concierge_backend-0.1.0-py3-none-any.whl" --require-wheel-install --smoke
```

Both pass: **five roots, 30 modules, 38 wheel entries, four migration assets**,
single unchanged head **20261201_0001**, zero import-time configuration reads,
network activity or database resources. Startup/cleanup pass; liveness 200 and
default fail-closed readiness 503. Migration inspection generates offline SQL
only; no database migration/connection occurs. Both environments pass dependency
health checks (34 editable/24 wheel distributions).

### Contract generation

```powershell
& .\tmp\milestone-3c\editable\Scripts\python.exe -I -B automation/codegen/export_openapi.py --output tmp/milestone-3c/openapi.json
& $npmExecutable run contracts:generate
& $npmExecutable run contracts:generate
```

Identical output SHA-256:
`06ce60a22f0fbb033c40c9606388ad4713b372b0bd0f49ddbea35cb6fdfa2ddf`.
Only the four existing paths are represented. The exporter tests verify exact
current routes/response shape, no inherited credential discovery or engine
construction, deterministic/redacted output and outside-checkout CLI execution.

## Remaining limitations and handoff

- No authentication, OIDC setup, account/bootstrap/ownership, API forwarding,
  persistence UI, business operation, admin app or later checkpoint is implemented.
- The original backend still has its explicitly synthetic unauthenticated API;
  do not expose it as a customer service. Its schema/behavior is unchanged.
- Dynamic detail rendering does not prove UUID validation, existence or access.
- Browser checks establish focused local semantics and widths, not full WCAG,
  browser-matrix, performance, production TLS, security or deployment readiness.
- Registry audit and pattern/canary scans are limited time-specific checks.
  The machine's old Node remains installed; use the verified private runtime.
- Existing HTTPX warning remains; no unrelated dependency upgrade is attempted.
  Historical 2F stale-lock diagnostics remain inconclusive and unchanged.
- All 17 OPEN identifiers remain; only previously approved local 3B scope is
  recorded as accepted. Production identity, delegated/payer authority, broad
  customer MVP, worker packaging and release decisions remain open.
- No PostgreSQL/Docker/identity-provider command, Git staging, commit, push, PR,
  merge or checkpoint 3D-3G action occurred. No old database/container/volume or
  retained allocation was accessed or modified. Independent review is next.

## Repository verification and preservation

Executed `automation/validation/Test-RepositoryFoundation.ps1`: exit **0**,
**143** blueprint directories, **9** required documents, **647** local Markdown
links, **25** ignore protections and **214** Git-visible files scanned against
six limited credential-pattern groups. No potential credential was reported.
Executed `git --no-optional-locks diff --check`: exit **0**.
Final source inventory and new/modified files were inspected; dependency lock
URLs/integrities and generated contract types were validated. No proposed source
file exceeds 1 MB and no binary, environment file, wheel, cache, runtime or test
artifact enters the Git-visible change set.

Preservation audit: **173** original files unchanged; the only **9** original
modifications are the authorized packaging/current-documentation files listed
below. All original API/domain/shared/database modules, migration assets,
historical baselines/specifications and `uv.lock` retain their original hashes.
All **1,497** owner-environment file hashes match preflight. All 17 OPEN rows
remain represented in the original foundation and the reconciled limitations.
All original Milestone 2 criteria/sequence remain byte-identical.

Final branch is `feat/milestone-3-frontend-identity`; HEAD remains
`395b1d972813ea949c5dd4fd4f6a1d61577b4919`. Index entries match preflight;
no staged files or conflicts. No commit/push/PR/merge or later checkpoint.
Sanitized source/preservation/audit records are retained under ignored
`tmp/milestone-3c/`; this document states the acceptance evidence without
requiring those local files. PostgreSQL, Docker and identity-provider resources
were neither queried nor modified. The only temporary service was the owned
loopback frontend preview, which was stopped and its port verified closed.

## Complete Git-visible change inventory

**9 modified, 32 created, 0 deleted; all unstaged.** Ignored runtimes, environments,
wheel/build output, JUnit reports and local evidence are not proposed source files.

| Status | Repository path |
| --- | --- |
| Modified | [.gitignore](../../.gitignore) |
| Modified | [AGENTS.md](../../AGENTS.md) |
| Modified | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Modified | [README.md](../../README.md) |
| Modified | [automation/validation/verify_python_package.py](../../automation/validation/verify_python_package.py) |
| Modified | [docs/architecture/SYSTEM_OVERVIEW.md](../../docs/architecture/SYSTEM_OVERVIEW.md) |
| Modified | [docs/development/LOCAL_SETUP.md](../../docs/development/LOCAL_SETUP.md) |
| Modified | [docs/limitations/KNOWN_LIMITATIONS.md](../../docs/limitations/KNOWN_LIMITATIONS.md) |
| Modified | [pyproject.toml](../../pyproject.toml) |
| Created | [.node-version](../../.node-version) |
| Created | [.npmrc](../../.npmrc) |
| Created | [apps/web/eslint.config.mjs](../../apps/web/eslint.config.mjs) |
| Created | [apps/web/next.config.ts](../../apps/web/next.config.ts) |
| Created | [apps/web/package.json](../../apps/web/package.json) |
| Created | [apps/web/src/app/account/page.tsx](../../apps/web/src/app/account/page.tsx) |
| Created | [apps/web/src/app/dashboard/page.tsx](../../apps/web/src/app/dashboard/page.tsx) |
| Created | [apps/web/src/app/globals.css](../../apps/web/src/app/globals.css) |
| Created | [apps/web/src/app/layout.tsx](../../apps/web/src/app/layout.tsx) |
| Created | [apps/web/src/app/not-found.tsx](../../apps/web/src/app/not-found.tsx) |
| Created | [apps/web/src/app/page.tsx](../../apps/web/src/app/page.tsx) |
| Created | [apps/web/src/app/trips/\[tripId\]/page.tsx](../../apps/web/src/app/trips/[tripId]/page.tsx) |
| Created | [apps/web/src/app/trips/loading.tsx](../../apps/web/src/app/trips/loading.tsx) |
| Created | [apps/web/src/app/trips/new/page.tsx](../../apps/web/src/app/trips/new/page.tsx) |
| Created | [apps/web/src/app/trips/page.tsx](../../apps/web/src/app/trips/page.tsx) |
| Created | [apps/web/src/components/app-shell.tsx](../../apps/web/src/components/app-shell.tsx) |
| Created | [apps/web/src/components/content-state.tsx](../../apps/web/src/components/content-state.tsx) |
| Created | [apps/web/src/features/overview.tsx](../../apps/web/src/features/overview.tsx) |
| Created | [apps/web/src/lib/api/README.md](../../apps/web/src/lib/api/README.md) |
| Created | [apps/web/src/lib/api/contracts.d.ts](../../apps/web/src/lib/api/contracts.d.ts) |
| Created | [apps/web/tests/foundation.test.tsx](../../apps/web/tests/foundation.test.tsx) |
| Created | [apps/web/tests/setup.ts](../../apps/web/tests/setup.ts) |
| Created | [apps/web/tsconfig.json](../../apps/web/tsconfig.json) |
| Created | [apps/web/vitest.config.ts](../../apps/web/vitest.config.ts) |
| Created | [automation/codegen/export_openapi.py](../../automation/codegen/export_openapi.py) |
| Created | [docs/decisions/ADR-0003-frontend-and-local-identity-conventions.md](../../docs/decisions/ADR-0003-frontend-and-local-identity-conventions.md) |
| Created | [docs/development/FRONTEND_SETUP.md](../../docs/development/FRONTEND_SETUP.md) |
| Created | [docs/engineering-log/MILESTONE_3C_BASELINE.md](../../docs/engineering-log/MILESTONE_3C_BASELINE.md) |
| Created | [package-lock.json](../../package-lock.json) |
| Created | [package.json](../../package.json) |
| Created | [packages/security/__init__.py](../../packages/security/__init__.py) |
| Created | [tests/unit/test_openapi_export.py](../../tests/unit/test_openapi_export.py) |
