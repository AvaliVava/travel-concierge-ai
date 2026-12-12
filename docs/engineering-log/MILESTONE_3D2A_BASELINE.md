# Milestone 3D.2a: offline BFF configuration and identity-only sessions

Recorded: 2026-12-08. Status: **implemented and offline-verified; pending independent review**.
Authority: explicit owner 3D.2a task; the prior readiness assessment did not itself
authorize implementation. [Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md)
and [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md)
remain governing architecture. [Exact current contract](../development/BFF_SESSION_FOUNDATION.md).
No historical 3C/3D.1 report, production behavior or later checkpoint is changed.

## Preflight

Origin: https://github.com/AvaliVava/travel-concierge-ai.git.
Branch: feat/milestone-3d-bff-oidc-sessions.
HEAD: 22662af9d4402a577774c88837718a72e6b09976 (PR #4 merge).
Clean working tree/index, no conflicts. Committed 3D.1 source/report confirmed.
All 218 starting Git-visible files were hashed. The complete previously read
Foundation bytes match the preserved baseline. All 17 OPEN rows remain.

Used only the existing isolated Node **26.14.0**, bundled npm **11.21.3** and
existing Python **3.11.9**. Global tools were not modified. Eight protected
environments/runtimes were hashed: the seven Python environments plus the private
Node distribution, **19,932 files** total. Starting records and validation artifacts
are under ignored tmp/milestone-3d2a; they are not proposed source.

## Dependency selection and isolated resolution

Selected exact **jose 6.3.1**: MIT, universal ESM/WebCrypto, no runtime or peer
dependencies. The downloaded package documents Node support. Its actual Node
26.14.0 ESM authenticated-encryption smoke passed; strict TypeScript 5.9.3 and
Next.js 16.5.0 server builds subsequently passed. No claim of all-platform support.
Added only **server-only 0.0.1**, also MIT/dependency-free, as the standard
server-import poison marker. No openid-client or other OIDC/session library.

Sources were official HTTPS registry.npmjs.org package metadata/tarballs and its
bulk advisory endpoint. Both tarball SHA-512 hashes match official metadata and
the resolved lock:

| Package | Verified integrity |
| --- | --- |
| jose 6.3.1 | sha512-mk93iX+xGxYGLrE4ClUZQ7ejfBIr6BO8ZZJ0/sFHlMAA1lJJRkVTN1eOOf+OWHvX6d0yEAixxyPOE7P6oZhOEg== |
| server-only 0.0.1 | sha512-qepMx2JxAa5jjfzxG79yPPq+8BuFToHd1hm7kI+Z4zAq1ftQiP7HcxMhDDItrbtwVeLg/cY2JnKnrcFkmiswNA== |

The bulk advisory response for the two exact versions was `{}`. This is limited
time-specific registry evidence, not a comprehensive audit, publisher-signature
or provenance verification. No unrelated website/provider was contacted.

Copied the unchanged root manifest/lock and frontend manifest to a fresh ignored
workspace before resolution. Added only the two requirements there, without
upgrade/force/legacy-peer-deps flags. Registry/user/global npm configurations
were explicit; user credential configuration was not loaded. Update notifier
was disabled after the first invocation described below. Only the validated
resolver-produced lock was adopted; it was not manually constructed.

Lock comparison: **328 -> 330 entries**. All **327** other existing package
records are structurally identical; the apps/web record changes only to declare
the two dependencies. No existing version changed or package was removed.
Root npm workspace/tool pins and Python lock/manifest remain unchanged.
Locked `npm ci --ignore-scripts --no-audit --no-fund` in the isolated copy added
**258** applicable Windows packages in **54s**, exit 0. No old node_modules or
protected runtime was installed into. New registry/cache files stay task-local.

## Implementation inventory

**Two modified:**

- [Frontend manifest](../../apps/web/package.json): exact new dependencies and
  separate component/server scripts; default test executes both.
- [Root npm lock](../../package-lock.json): only the resolver-approved graph delta.

**Nine new:**

- [Configuration](../../apps/web/src/lib/auth/config.server.ts).
- [Session codec](../../apps/web/src/lib/auth/session.server.ts).
- [Cookie attributes](../../apps/web/src/lib/auth/cookies.server.ts).
- [Node test configuration](../../apps/web/vitest.server.config.ts).
- [Offline server setup](../../apps/web/tests/server/setup.ts).
- [Session/configuration tests](../../apps/web/tests/server/session.test.ts).
- [Fresh import tests](../../apps/web/tests/server/inert.test.ts).
- [Session contract](../development/BFF_SESSION_FOUNDATION.md).
- This execution record.

No application page, navigation, frontend component, existing component test,
backend, generated API declaration, migration or approved historical report changed.

## Failures investigated and bounded corrections

1. PowerShell's terminating treatment of native npm diagnostic stderr interrupted
   the first resolver. Its candidate lock remained unchanged and no npm process
   remained. npm had also requested its own update metadata on the official
   registry. Recovery used captured subprocess output and disabled the notifier;
   full isolated resolution passed with no graph churn.
2. Initial server collection selected server-only's deliberate poison entry:
   **zero tests collected**. The Node harness now resolves the real react-server
   condition with server-only inlined for SSR. It does not replace crypto/marker
   implementations. Subsequent production client-import rejection confirms the
   production guard remains active.
3. First collected run: **140 passed, 1 failed**. Key-copy regression discovered
   Buffer.slice() aliasing. Corrected only the new configuration module to copy
   with new Uint8Array, both at private storage and key retrieval. Retained the
   mutation regression; assertion output no longer prints ephemeral test keys.
4. Strict typing initially found unknown sid/csrf outputs, intentional malformed
   fixture claim types and the child ProcessEnv NODE_ENV requirement. Added real
   runtime string guards, explicit test-only adversarial typing, and NODE_ENV=test
   for the isolated import child; no compiler options or negative tests weakened.
5. First fresh-process guard blocked the module loader's own readFileSync/openSync
   chain: **142 passed, 1 failed**. Allowed only known compiled fixture/dependency
   module paths for loader reads; private-file reads/writes, environment, network, timers
   and crypto/resource operations remain denied. Guard probes demonstrate they
   reject an environment read, .env read and fetch attempt.
   Final hardening places jose/server-only imports themselves under these guards,
   rather than preloading those dependencies before the guarded application import.
6. Extra Python regression initially used a basetemp inside the checkout:
   **352 passed, 1 failed**, exactly the existing outside-checkout assertion.
   Reran unchanged tests with a fresh external basetemp: **353 passed**. This was
   execution setup, not a Python defect, and no Python source/test was edited.
7. The first foundation scan flagged two literal synthetic userinfo-URL fixtures.
   They were not real credentials. Replaced only those fixtures with URLs built
   using generated in-memory userinfo, retaining the same rejection coverage.
   The validator and its credential rules were not weakened or changed.

Raw diagnostic reports contain only synthetic test data, never owner credentials;
they remain ignored. No failed run is presented as a successful verification.

## Final executed checks

| Check | Actual result |
| --- | --- |
| Node server session/configuration/import tests | **143 passed**, two files, 679ms in the latest combined run |
| Default npm test command | **16 unchanged component + 143 server passed**, 159 total, command exit 0 |
| Type check | next typegen + tsc --noEmit, exit 0 |
| Lint | ESLint --max-warnings 0, exit 0 |
| Next server import probe | Production compilation successful, exit 0 |
| Next client import probe | Expected exit 1 with explicit server-only/Client Component errors |
| Final exact-source production build | Exit 0; unchanged application route set; 3.88s command duration |
| Existing Python regressions | **353 passed**, one pre-existing Starlette/HTTPX warning, 13.04s |
| Installed npm dependency health | npm ls --all --json, exit 0, no dependency problems |

The temporary import-probe page existed only in the ignored validation copy,
was never served or committed, and was removed before the final exact-source
build. No login/callback/logout or API handler was created. Build canary scans
cover generated browser text assets and prerendered HTML/RSC, not all possible
data flows; no private canary was found. No real auth configuration was needed.

### Exact command forms

From the isolated copy at tmp/milestone-3d2a/dependency-evaluation, using the
absolute pinned node.exe and its bundled npm-cli.js (not global npm):

```powershell
& $nodeExecutable $npmCli install --package-lock-only --ignore-scripts --no-audit --no-fund --update-notifier=false --registry=https://registry.npmjs.org --cache $taskCache --userconfig $emptyUserConfig --globalconfig $emptyGlobalConfig
& $nodeExecutable $npmCli ci --ignore-scripts --no-audit --no-fund --update-notifier=false --registry=https://registry.npmjs.org --cache $taskCache --userconfig $emptyUserConfig --globalconfig $emptyGlobalConfig
& $nodeExecutable $npmCli run typecheck
& $nodeExecutable $npmCli run lint
& $nodeExecutable $npmCli run test
& $nodeExecutable $npmCli run build
```

The Node suite also ran directly from apps/web using the installed Vitest entry:
`node vitest.mjs run --config vitest.server.config.ts --reporter=default --reporter=junit --outputFile=<report>`.
Actual absolute command/cwd/exit records and stdout/stderr are in task-local reports.
The pinned runtime directory is tmp/milestone-3c/node-v26.14.0-win-x64; its
npm-cli.js is node_modules/npm/bin/npm-cli.js. Its PATH was set only for child
processes. NEXT_TELEMETRY_DISABLED=1 was used. No broad npm lifecycle scripts ran.

From the real repository, using unchanged existing Python:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_ADDOPTS = '-p no:cacheprovider'
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-pqmtz7/milestone-3d2a-python-regression --junitxml tmp/milestone-3d2a/reports/python-regressions-final.xml
```

## Limitations and next review gate

The exact version-1 session is identity-only. It cannot prove provider identity,
authorize an API operation, bootstrap accounts or revoke copied sessions. HTTP
cookie delivery, browser behavior, CSRF enforcement, Keycloak interoperability,
key provisioning/rotation and production security remain unverified. Secret
length/encoding checks do not prove random generation or safe external handling.

3D.2b needs separate authority for OIDC dependencies, bounded transaction state,
state/nonce/PKCE/replay policies, client/profile metadata and transport/error
contracts. Access-token retention needs an explicitly reviewed future format;
it is not silently added to this identity-only payload. Accounts/ownership stay
3E and real-provider/browser acceptance stays 3F. All 17 OPEN identifiers remain.
No services, databases, migrations, Docker, cloud, staging, commit, push, PR,
merge, or later-checkpoint operation is part of this execution. Stop for review.

## Repository verification and preservation

Foundation validator passed: **143** blueprint directories, **9** required
documents, **694** local Markdown links, **25** ignore protections and **227**
Git-visible files scanned using six limited credential-pattern groups. No
remaining candidate was reported; this is not proof of absence of every secret.
Both git diff --check and git diff --cached --check pass. New files were also
checked for trailing whitespace and inspected, not omitted from tracked diffs.

Preservation audit passed: **216** original files unchanged, only the two approved
manifest/lock modifications, exactly nine new source/doc files and no deletions.
All **19,932** protected environment/runtime files match their preflight bytes.
The unchanged original pages/components/tests, backend/identity modules, schema,
migration, generated OpenAPI declarations, Foundation/17 OPEN rows, Python lock
and historical checkpoint evidence are included in that original-file check.
No database/container contents were queried or modified; preserved source/data
evidence is not a new live data verification.

The isolated tested code copy matches every working-tree source byte; only
subsequent additions to this evidence document were not inputs to prior code
checks. Final documentation is synchronized separately. Production canary scan:
**112** browser/prerender text assets checked, zero canary hits; limited coverage.
No runtime auth secrets or real identity data were supplied.

Final source/status hashes and the tested-copy/preservation records are retained
under ignored tmp/milestone-3d2a/reports. The preflight record is not overwritten.
Branch and HEAD remain the preflight values; index bytes remain unchanged, with
no staged files or conflicts. No commit, push, PR or merge. No later checkpoint.

## Qualification closure - 2026-12-12

This is an appended continuation record, not a rewrite of the 2026-12-08 results.
The independent source/security audit concluded **Accept with qualifications**:
L1 and L2 were Low; no Critical, High or Medium defect was confirmed. The owner
subsequently authorized only these corrections, their tests and documentation.
**Both technical closure criteria are satisfied; owner review remains pending.**
No authentication route, OIDC transaction, account, provider integration or new
cryptographic profile is authorized by this record. The production session codec
and cookie policy are byte-for-byte unchanged from the audited implementation.

### Revalidated starting state and preservation authority

Repository: AvaliVava/travel-concierge-ai. Branch:
`feat/milestone-3d-bff-oidc-sessions`. HEAD:
`22662af9d4402a577774c88837718a72e6b09976`.
All **227** Git-visible file hashes matched the original final source snapshot;
the expected **2 modified + 9 untracked** paths remained, without staging or
conflicts. The index SHA-256 was
`8b86d8bf98dab14c824f126b740b9360f764b34a208a7497ed8a2ee3f29eeb23`.
Eight protected environments/runtimes (**19,932 files**), **237** earlier
implementation evidence files and **32** independent-audit artifacts were
verified before correction. Original snapshots/reports were not overwritten.

### L1 - empty issuer query/fragment delimiters

- **Finding:** Low configuration-validation gap, not a demonstrated authentication
  bypass. URL.search and URL.hash return empty strings for empty delimiters;
  issuer values ending in `?`, `#` or `?#` could pass the previous predicate.
  The independent audit reproduced trailing `?` and `#` acceptance, while
  nonempty query/fragment values were already rejected.
- **Correction:** [configuration validation](../../apps/web/src/lib/auth/config.server.ts)
  now checks the original URL string for literal query/fragment delimiters,
  rather than relying on the parsed search/hash truthiness. Existing exact
  canonical-URL, scheme, origin and loopback-profile restrictions remain.
  Percent-encoded question/hash characters in path data are not delimiters.
- **Regression:** [server tests](../../apps/web/tests/server/session.test.ts)
  add **13 rejection cases and 6 accepted controls**. They cover empty/nonempty
  delimiters, delimiter combinations, canonical root/path/trailing slash/port,
  percent-encoded path data, uppercase-host/default-port/dot-segment/backslash
  normalization and a stripped newline. No new issuer format is supported.
- **Before correction:** the new L1 tests against the original source produced
  **3 failed, 16 passed**, exit 1. The failures were the otherwise valid realm
  URLs ending in `?`, `#` and `?#`, not unavailable services/dependencies.
- **After correction:** all **19 L1 cases passed** in the focused run. Root-only
  empty-delimiter cases were already rejected by canonicalization and remain so.
- **Closure:** corrected and offline-verified; pending owner acceptance.

### L2 - isolated encryption-algorithm negative regression

**Original test and why a green result was insufficient.** The old alternative
fixture used `dir` + `A128GCM`, a new unrelated 16-byte key, and a header containing
only alg/enc. The application used its different configured 32-byte key and
required typ/origin headers. Library decryption with the fixture's own key
succeeded, but application rejection could therefore occur for several reasons.
It did not independently prove enforcement of the encryption allowlist. This
was a **Low test-quality defect, not a confirmed production encryption bypass**.

**Independent observations preserved.** The auditor found the original token
failed with `ERR_JWE_INVALID` using the application's actual key even without
the application algorithm policy. Separately, a valid same-key
`A128CBC-HS256` token with complete headers decrypted through the library but
was rejected by the real production codec. Thus production enforcement worked
before this correction; the old passing test did not establish that fact alone.
The original audit's probe-results and preservation reports remain unchanged.

**Exact correction.** The replacement test, named
`L2 rejects an otherwise valid same-key alternative encryption profile`, uses
the configured 256-bit key with `dir` + `A128CBC-HS256` (which accepts that key
size). It supplies the exact required application headers, correct origin,
version/identity/session/CSRF fields and valid iat/exp at the controlled clock.
Its only intended contract violation is enc. Real jose decryption explicitly
allowing that alternative succeeds; assertions compare the entire decrypted
payload and header with the valid fixture. The same token is then rejected by
the unchanged application with `invalid_session` at its primary allowlist.
No encryption mock, invalid key or missing binding masks the result.

**Detection evidence, confined to a disposable source copy.** The application
has two guards: the jose decryption allowlist and a later exact header check.
The corrected test was run against these controlled mutations:

| Disposable change | Observed corrected L2 test result | Interpretation |
| --- | --- | --- |
| Remove only contentEncryptionAlgorithms allowlist | **1 failed**, exit 1: received unsupported_format instead of invalid_session | Detects removal of the primary guard; the secondary check still safely rejects |
| Remove allowlist and later enc comparison | **1 failed**, exit 1: decoder resolved instead of rejecting | Detects the actual algorithm-policy bypass with all other input valid |
| Remove only later enc comparison | **1 passed**, exit 0 | Expected defense-in-depth control: primary allowlist still rejects; not independent proof of the secondary guard |

These expected failing mutation runs are not passing production regressions.
The actual production working tree was never weakened. The disposable decoder
was restored before the full suite and normal build. Its original and retained
production SHA-256 is
`42ffdf6d670848e3d191794e5db6ebe9459b2657fce29a191a4c409818ef202f`.
The production profile remains exactly `dir` + `A256GCM`.

**Closure:** the valid alternative decrypts through the library, the real codec
rejects it for the intended primary policy, and the corrected test detects the
isolated restriction-removal experiments. L2 technical closure is satisfied,
pending owner acceptance. This section deliberately retains the historical
weakness and audit evidence for the next owner-authorized Git commit; no commit
or staging was performed by this task.

### Final correction verification and reproduction

Used the unchanged pinned Node **26.14.0**, npm **11.21.3** and preserved installed
dependencies; no installation, upgrade, registry request or lockfile change.
Only four existing checkpoint files changed during closure: configuration,
session tests, the development contract and this appended execution record.
The complete proposed inventory remains **2 modified + 9 untracked files**.

All test/build outputs were written to a fresh isolated copy at
`C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-6oEZZu/q2/w`.
No secrets/environment files were copied. Existing dependencies were byte-copied
and hash-compared, including workspace-local ESLint dependencies; no protected
node_modules/environment was used as a writable test/build destination.
The task-local evidence runner and JSON/log/JUnit results are under ignored
`tmp/milestone-3d2a-closure`, separate from all previous evidence.

| Executed check | Result |
| --- | --- |
| Focused L1/L2, testNamePattern L1\|L2 | **20 passed**, 142 deliberately filtered out, exit 0 |
| Complete Node server suite | **162 passed**, 0 failed/skipped, exit 0 (160 session/configuration + 2 inert-import tests) |
| Existing jsdom component regressions | **16 passed**, 0 failed/skipped, exit 0 |
| Strict type check | next typegen + tsc --noEmit, exit 0 |
| ESLint | eslint . --max-warnings 0, exit 0, no warnings |
| Positive server-only import build | exit 0, disposable probe only |
| Negative Client Component import build | expected exit 1, explicit server-only/Client Component diagnostic |
| Normal production build after removing probe | exit 0, original application route set |
| Browser/prerender text-asset canary scan | **112** assets, **0** private-canary hits; limited leak check |

Exact command forms (pinned executables, offline npm settings, isolated cwd):

```powershell
# $copy = the fresh q2/w copy above; $out = repository tmp/milestone-3d2a-closure
# $node and $npmCli = the unchanged pinned Node distribution described earlier
# From $copy/apps/web:
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --testNamePattern 'L1|L2' --reporter=default --reporter=junit --outputFile=$out/focused-after-fix.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --reporter=default --reporter=junit --outputFile=$out/server-final.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.config.ts --reporter=default --reporter=junit --outputFile=$out/component-final.xml
# From $copy:
& $node $npmCli run typecheck
& $node $npmCli run lint
& $node $npmCli run build
```

The preserved JSON records contain exact absolute command/cwd/exit details.
The guarded fresh imports and poison-export test ran in the complete server suite;
Next's actual Client Component rejection was separately checked, not mocked.
The temporary probe existed only in the disposable copy and was removed before
the final build. Neither the deliberate mutation failures nor client-import
failure represents an application build failure.

The earlier **353 passing Python regressions** remain historical evidence, not
a newly rerun claim in this correction. Python/API/security/database/frontend
routes, manifests, lockfiles, migrations, historical reports and OPEN rows are
unchanged. No service, database, Docker or identity provider was contacted.
Offline closure does not establish browser cookie transport, real OIDC
interoperability, key entropy/provisioning, revocation or production readiness.
The copied-cookie replay limitation and all deferred 3D.2b decisions remain.

### Final static checks and retained evidence

From the repository, ran
`powershell -NoProfile -ExecutionPolicy Bypass -File automation/validation/Test-RepositoryFoundation.ps1`,
`git --no-optional-locks diff --check` and
`git --no-optional-locks diff --cached --check`: **all exit 0**. The foundation
validator checked **143** directories, **9** required documents, **697** local
Markdown links, **25** ignore protections and **227** Git-visible files with
six limited credential-pattern groups. A separate whitespace check includes the
four closure files even where they are still untracked. This is limited static
evidence, not a comprehensive credential/security audit.

The closure evidence directory retains distinct preflight, pre-fix L1 JUnit,
focused-after-fix JUnit, three L2 mutation JUnit/command records,
mutation-summary, server/component JUnit, typecheck/lint/build records,
positive/negative import-boundary records and static-check logs. Final
source/preservation snapshots are separate new closure records, not replacements
for the earlier implementation or independent-audit records. The final
preservation comparison covers unchanged source outside the four named files,
all eight protected environments, earlier evidence, branch/HEAD/index, and the
append-only nature of this baseline update. These records contain no actual
runtime credentials; intentional failing mutation diagnostics can contain
generated synthetic session fields and should not be confused with user data.
