# Static customer frontend: checkpoint 3C

Authority: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[accepted ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md)
and the owner's explicit 3C task. Results and exact local evidence are in the
[3C baseline](../engineering-log/MILESTONE_3C_BASELINE.md). No authentication,
API forwarding, database operation or identity-provider setup is included.

## Toolchain and installation

Use **Node 26.14.0 / npm 11.21.3**, matching the root engine/package-manager pins.
The observed global Node 26.13.0 predates the November security fixes; it was not
changed. The checkpoint uses an isolated official Windows x64 distribution under
ignored `tmp/milestone-3c/node-v26.14.0-win-x64/`. Do not use the unpatched global
binary for this workspace. See [Node security release](https://nodejs.org/en/blog/vulnerability/november-2026-security-releases/)
and [26.14.0 release](https://nodejs.org/en/blog/release/v26.14.0).

To reproduce that local runtime without modifying the machine installation,
download the ZIP and SHASUMS256 file from `https://nodejs.org/dist/v26.14.0/` into
a new ignored checkpoint directory. Compare the ZIP SHA-256 with the exact
`node-v26.14.0-win-x64.zip` entry before extraction. This run verified
`3a86e25cddbf8d669289f91130c59ba6b0d4a0f4726a5a1d85f26ea50806920c`.
Do not overwrite an existing runtime directory or disable TLS verification.

PowerShell, from the repository root with that verified runtime:

```powershell
$nodeDirectory = (Resolve-Path 'tmp/milestone-3c/node-v26.14.0-win-x64').Path
$npmExecutable = Join-Path $nodeDirectory 'npm.cmd'
$env:PATH = $nodeDirectory + ';' + $env:PATH
$env:NEXT_TELEMETRY_DISABLED = '1'
& $npmExecutable ci --ignore-scripts
& $npmExecutable run typecheck
& $npmExecutable run lint
& $npmExecutable test
& $npmExecutable run build
```

Dependency installation accesses the package registry; application tests/builds
need no API, database, Docker, identity provider, credentials or remote fonts.
Lifecycle scripts are disabled during install; verified prebuilt Windows native
packages support this workflow. Other platforms require their own verification.
The root workspace includes only [apps/web](../../apps/web/); there is one
[npm lockfile](../../package-lock.json). Never use force/legacy-peer-deps or
update locks implicitly to conceal conflicts. [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/)
is the locked install gate. A future dependency change requires explicit review.

## Selected versions and rationale

| Direct dependency/tool | Exact version |
| --- | --- |
| Next.js | 16.5.0 |
| React / React DOM | 19.3.1 / 19.3.1 |
| TypeScript | 5.9.3 |
| ESLint / @eslint/js | 10.16.0 / 10.0.1 |
| typescript-eslint / Next.js ESLint plugin | 8.74.0 / 16.5.0 |
| Vitest / Vite / React Vite plugin | 5.1.2 / 8.4.1 / 6.3.1 |
| jsdom | 31.0.1 |
| Testing Library React / DOM | 16.3.3 / 10.4.2 |
| Testing Library jest-dom / user-event | 8.0.0 / 14.6.14 |
| @types/node / @types/react / @types/react-dom | 26.6.11 / 19.3.3 / 19.3.0 |
| openapi-typescript | 7.13.0 |

Registry metadata and actual locked installation validate peer compatibility.
Next.js requires Node >=20.9; Vitest/jsdom accept Node 26. TypeScript 7 is outside
the Next.js lint ecosystem's declared range; the generator requires 5.x, so 5.9.3
is the compatible intersection. ESLint 9 emitted an unsupported-version warning;
the final explicit ESLint 10/TypeScript/Next plugin stack avoids that dependency
chain. Vite is used only for component tests; Next.js owns application builds.
Next's bundled Turbopack is not the prohibited Turborepo monorepo tool.

All direct versions are exact; transitives and integrity hashes are locked.
An audit result is limited known-advisory evidence, not a security guarantee.
No Python dependency/authentication library is added and [uv.lock](../../uv.lock)
remains unchanged.

## Presentation and route boundaries

- `/` and `/dashboard`: static overview, shared navigation and scope notice.
- `/trips`: empty-state presentation without claiming stored data is empty.
- `/trips/new`: labeled, disabled input/button with no form submission.
- `/trips/[tripId]`: unavailable-state shell, not identifier validation or lookup.
  `/trips/preview` demonstrates the layout; it is not a synthetic database row.
- `/account`: unavailable account/sign-in presentation, no user identity.
- Next.js loading/not-found presentation: interface state and navigation recovery.

There are no Route Handlers, middleware, sessions, secrets, HTTP client, forwarding
or SQL connections. Server-rendering the dynamic detail segment is presentation
only, not business functionality. The layout has a skip link, semantic landmarks,
keyboard focus styles, wrapping navigation and a narrow-screen single-column grid.
Component tests prohibit fetch/XHR/WebSocket calls. They establish focused
semantics and disabled behavior, not a complete accessibility certification.
No external images/fonts or large component library is used.

Optional local preview, after confirming the chosen port is unused:

```powershell
& $npmExecutable run start -- --port 3173
```

The script binds IPv4 loopback only. Stop only that foreground process with
Ctrl+C; never stop unrelated services. The development script also binds
`127.0.0.1`. No identity provider or business API should be started for 3C.

## Offline TypeScript contract generation

The [exporter](../../automation/codegen/export_openapi.py) constructs the installed
API with synthetic settings and an empty tool-local environment during factory
revalidation. It restores the environment immediately, never enters lifespan,
and does not construct a database resource. This technique is for standalone
single-threaded development tooling, never application request handling.

Using the separately installed checkpoint Python environment:

```powershell
& .\tmp\milestone-3c\editable\Scripts\python.exe -I -B automation/codegen/export_openapi.py --output tmp/milestone-3c/openapi.json
& $npmExecutable run contracts:generate
git diff -- apps/web/src/lib/api/contracts.d.ts
```

The [declarations](../../apps/web/src/lib/api/contracts.d.ts) describe only the
existing four Milestone 2 health/draft paths. They add no endpoints, requests,
authentication or ownership. Schema export and repeated generation must be
deterministic; review any later diff as part of its API integration checkpoint.
No browser runtime imports or calls these types in 3C.

## Python packaging and preserved resources

Use the existing pinned uv executable in `tmp/milestone-2b/tools/Scripts/uv.exe`.
It is not on this shell's PATH. Set `UV_PROJECT_ENVIRONMENT` to a new ignored
checkpoint environment before locked sync; never replace or sync the owner's
original environment. Full commands and outside-checkout paths are in the
[3C evidence](../engineering-log/MILESTONE_3C_BASELINE.md).

The only new Python package is the inert `travel_concierge_security` initializer.
The other four roots, backend behavior, migration head/assets and dependency
graph remain unchanged. Wheel checks inspect packaged metadata/offline SQL only;
they do not connect to PostgreSQL or execute a database migration.

No live PostgreSQL suite or Docker command belongs to 3C. Historical local
database setup remains documented in [local setup](LOCAL_SETUP.md), not newly
authorized here. No production readiness, identity flow or business integration
is claimed. Checkpoint 3D and every later action require separate authorization.
