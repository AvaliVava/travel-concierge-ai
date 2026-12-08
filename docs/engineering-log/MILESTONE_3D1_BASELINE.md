# Milestone 3D.1: offline API identity boundary

Recorded: 2026-12-08. Status: **implemented and offline-verified; awaiting
independent review**. No real provider interoperability or production readiness.

Authority: the owner's explicit 3D.1 implementation task and successive bounded
official-PyPI recovery authorizations; [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md)
and [ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md).
The latest owner task supersedes historical 3C-only restrictions for 3D.1 only.
[Exact implemented contract](../development/API_IDENTITY_BOUNDARY.md).

## Preflight and preserved starting state

Verified origin https://github.com/AvaliVava/travel-concierge-ai.git, branch
feat/milestone-3d-api-identity-boundary, HEAD
bfc26754136d6a5dc181e5315d32f00b38cefa21, clean tree, no staged files/conflicts.
No branch was created/switched. All 214 original Git-visible files and five old
environments were hashed. Protected environment file counts: owner .venv 1,497;
2B editable/wheel 3,586/2,219; 3C editable/wheel 3,267/1,785: 12,354 total.
The original [3C baseline](MILESTONE_3C_BASELINE.md) and all prior reports remain
historical and unmodified. Milestone 3C merged through PR #3 at the starting HEAD.

Starting manifest SHA-256:
52533cf5698d96a1349294424759837c8b904bec9c27fffffe591703d1c266b0.
Starting lock SHA-256:
d7f666ba1a77466f147b343ac4fe28aa453e7cde94653a0ef31fa6ffe205171a.
Original preservation record: ignored tmp/milestone-3d1/preflight.json.

## Dependency recovery and exact graph

The first offline attempt could not find PyJWT 2.15.1 in cache. After limited
PyPI permission, the standalone new requirement resolved, but full-project offline
resolution lacked Alembic metadata. These were environment limitations, not proof
of incompatibility; their original evidence is retained. The owner then permitted
official metadata/artifacts for the existing baseline and necessary dependencies.

A copied, initially unmodified lock and copied manifest plus only the exact
PyJWT crypto requirement were used. uv's existing-lock preference was retained;
no upgrade flags or manual lock construction. Complete resolution succeeded.
**34 existing entries retain their versions; no removed/version-changed entry.
All 33 existing registry-package records remain structurally identical.**
The project record changes only for its new requirement; four new entries produce
38 total lock entries. New chain: PyJWT 2.15.1 -> cryptography 51.0.1 ->
cffi 2.1.1 -> pycparser 3.12, with applicable interpreter markers.

Only HTTPS pypi.org and files.pythonhosted.org were used. Resolver/installer
ran with sanitized tool environment, explicit official index, configuration and
keyring lookup disabled; no credentials/private project data were uploaded.
The following is the union of network-accessed packages and selected versions
during recovery/resolution/artifact checks. Index queries contain release listings;
this table records the selected version, not a claim that only that listing existed.
Exact request URLs are in ignored dependency-evaluation/verified-resolution.json
and full resolver/installer logs.

| Package | Selected version |
| --- | --- |
| alembic | 1.20.1 |
| annotated-doc | 0.0.6 |
| annotated-types | 0.8.0 |
| anyio | 4.16.0 |
| certifi | 2026.10.23 |
| cffi | 2.1.1 |
| click | 8.5.1 |
| colorama | 0.4.6 |
| cryptography | 51.0.1 |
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
| pycparser | 3.12 |
| pydantic | 2.14.3 |
| pydantic-core | 2.50.4 |
| pydantic-settings | 2.16.3 |
| pygments | 2.21.0 |
| pyjwt | 2.15.1 |
| pytest | 9.2.0 |
| python-dotenv | 1.2.4 |
| setuptools | 84.2.1 |
| sqlalchemy | 2.1.8 |
| starlette | 1.10.0 |
| typing-extensions | 4.16.0 |
| typing-inspection | 0.4.5 |
| tzdata | 2026.6 |
| uvicorn | 0.54.0 |

Four compatible non-yanked Windows AMD64/Python 3.11 wheels were downloaded.
Their bytes matched both official release JSON SHA-256 values and candidate-lock
hashes. PyJWT/pycparser are universal wheels; cryptography uses cp311-abi3-win_amd64,
cffi cp311-cp311-win_amd64. Requires-Python metadata accepts 3.11.9.

| New distribution | Verified SHA-256 |
| --- | --- |
| cffi | 42f6930c31dc7f50732c9ae793c2786c7b6b044195967bbdde40bb9be81c4cc0 |
| cryptography | 4cff43c6fde29acf0466adca952a9be5832e08fc4486d2e2bc500578b15c4854 |
| pycparser | a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e |
| pyjwt | 42d59d631f7768a1028a64c7ff581a9bf7519804daf91fc5b6c56e30eec5e193 |

All four official release JSON vulnerability lists were empty at this check.
This is limited registry-advisory evidence, not a comprehensive security audit,
source audit, production certification or independent vulnerability database scan.
No unrelated website/advisory service was contacted. The new wheel environment's
runtime dependencies were installed offline with exported lock hashes required.

Final lock SHA-256: af95a45cd60d55683969adcb828acc20a9bb300af05998681667f3efac4debf2.
Final manifest SHA-256: 088169f91ca17251cf8eb4ce1ad87ff00387355c687e99627598d0e10056d96c.
Wheel SHA-256: 0c98ef3f393811d999196677b740098a723941626c682cb38518f2abcc116a3e.

## Implementation and narrow contract changes

- New offline verifier with trusted injected static RSA public keys, fixed RS256,
  exact issuer/API audience, strict subject/time types, five-minute claim lifetime,
  0-30-second allowance, signed typ Bearer and exact configured azp.
- Exact approved business scopes; openid is protocol-only. Roles/groups do not
  create permissions. A principal is not an account or resource-ownership grant.
- Bounded token input (8,192 characters), 1-16 trusted keys and one eligible-token
  lookup. No runtime JWKS, file-key discovery, environment or provider fallback.
- Optional verifier injection into existing AppDependencies and reusable identity/
  permission dependencies. No public demo route; only test-owned routes use them.
- Existing error envelope gains fixed 401 authentication_required + Bearer
  challenge, and 403 permission_denied. Provider/configuration/programming failures
  remain sanitized 500 internal_error rather than being mislabeled credentials.
- Security initializer documentation corrected; five import roots unchanged.
- README current capability/test status reconciled; prior checkpoint reports unchanged.
- Synthetic POST/GET routes, domain/repository/transaction code, four public paths,
  original migration/model and readiness remain unchanged.

Fresh offline OpenAPI export matches 3C exactly:
b7b21f7d349610404317513a48ace6d91d1188559ea51348bdad0f90b98eb4d0.
Generated TypeScript declarations and all frontend files remain unchanged.

## Tests, diagnoses and observed results

Initial focused run: **128 passed, 4 failed**, one existing warning. Failures:
the normal encoder refused an invalid issuer type and two invalid kid types;
an unsupported critical header was rejected earlier by the normal parser.
Root cause was adversarial-fixture generation/expected rejection stage, not an
application signature bypass. Correction affected only the new test file:
an isolated library JWS signer can encode malformed fixtures, never verify them;
the normal production decoder remains enabled. Intended reasons were corrected.
Original XML and first-test-diagnosis.json are retained.

Subsequent focused run: **132 passed**, one warning, 2.34s. Additional boundary/
import tests then produced **339 passed**, one warning, 19.04s and a final full
run of **340 passed**, one warning, **15.21s**: 198 original regressions + 142
new identity tests, no failures/skips. After strengthening INFO-log assertions,
the affected subset also passed: **5 passed, 137 deselected**, one warning, 0.91s.
The subset is not five additional unique tests. A final source review also changed
the rejected HS256 attack fixture to generate its signing material in memory:
**3 passed, 139 deselected**, one warning, 0.81s. No production code changed after
the full run; the changed test assertions/fixture were covered by these subsets.

The warning is the pre-existing HTTPX/Starlette deprecation. No unrelated HTTPX
upgrade or HTTPX2 dependency was added.

| Coverage | Observed result |
| --- | --- |
| Valid signature/identity, string and array audience, exact business scopes | Pass; principal immutable, no account creation |
| Missing/wrong/duplicate bearer credentials, query/cookie fallback, malformed/oversized token | Pass; sanitized 401 + fixed challenge |
| Wrong/corrupted signature, unknown/missing/untrusted kid, none/HS256/RS512, key URLs/extensions | Pass; fixed trust/algorithm boundary; no discovery |
| Required claims, exact issuer/audience, invalid subject/time types, future/expired/impossible/overlong timing | Pass; direct rejection reasons checked before HTTP projection |
| 0/30-second expiry, nbf and iat boundaries | Pass with controlled library clock |
| ID/Refresh/wrong-purpose token and wrong client | Pass even with otherwise valid signature/API audience |
| Missing/near-match scopes, roles/groups, protocol-only scope | Pass; no business permission, verified-but-insufficient returns 403 |
| Invalid key/profile configuration and provider/internal failure | Pass; configuration rejected or safe 500, never converted to 401 |
| Tokens/claims/raw HTTP details and provider exceptions in responses/INFO application logs | Pass; logs actually captured; no sensitive echoes |
| Fresh identity import under environment/file/network/key-generation guards | Pass in isolated subprocess |
| Existing API/OpenAPI/validation/transactions/readiness/packaging regressions | 198 unchanged cases pass |

Tests generate private RSA keys in memory only. No test key material is committed.
No Keycloak, PostgreSQL, Docker, identity account or external application service
was used. Existing offline guard tests collect live-test modules and verify
missing-target failure without reading live credentials or connecting.

## Exact successful commands

Paths below are from this execution, not proposed provider setup. Python 3.11.9,
uv 0.13.8, setuptools 84.2.1; Windows AMD64. Resolver and sync ran through a sanitized
subprocess environment; only the new editable target was set as UV_PROJECT_ENVIRONMENT.
No old environment was synced or recreated. All commands below exited 0.

~~~powershell
$uvExecutable = 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-2b/tools/Scripts/uv.exe'
$sourcePython = 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-3c/editable/Scripts/python.exe'
& $uvExecutable --no-config --verbose lock --no-python-downloads --default-index https://pypi.org/simple --keyring-provider disabled --project tmp/milestone-3d1/dependency-evaluation --python $sourcePython
~~~

All original package versions/registry records were compared before adopting
uv's candidate lock. The project manifest changed by one requirement only.

~~~powershell
$env:UV_PROJECT_ENVIRONMENT = 'C:/Users/VaVa/Desktop/travel-concierge-ai/tmp/milestone-3d1/editable'
& $uvExecutable --no-config --verbose sync --locked --no-python-downloads --default-index https://pypi.org/simple --keyring-provider disabled --find-links tmp/milestone-3d1/dependency-evaluation/verified-wheels --link-mode copy --python $sourcePython
& $uvExecutable --no-config lock --check --offline
& $uvExecutable --no-config pip check --python tmp/milestone-3d1/editable/Scripts/python.exe
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-cGGH9G/milestone-3d1-regression-final --junitxml tmp/milestone-3d1/offline-tests-final.xml
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest tests/unit/test_identity.py -q --tb=short --show-capture=no -k 'redaction or provider_and_internal' --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-cGGH9G/milestone-3d1-log-redaction --junitxml tmp/milestone-3d1/log-redaction-tests.xml
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest tests/unit/test_identity.py -q --tb=short --show-capture=no -k algorithm_is_fixed --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-cGGH9G/milestone-3d1-algorithm-final --junitxml tmp/milestone-3d1/algorithm-tests-final.xml
& $uvExecutable --no-config build --wheel --offline --no-build-isolation --python tmp/milestone-3d1/editable/Scripts/python.exe --out-dir tmp/milestone-3d1/dist
& $uvExecutable --no-config export --locked --offline --no-dev --no-emit-project --format requirements-txt --output-file tmp/milestone-3d1/runtime-requirements.txt
& $uvExecutable --no-config venv --no-python-downloads --python $sourcePython tmp/milestone-3d1/wheel
& $uvExecutable --no-config pip sync --offline --require-hashes --only-binary :all: --link-mode copy --python tmp/milestone-3d1/wheel/Scripts/python.exe --find-links tmp/milestone-3d1/dependency-evaluation/verified-wheels tmp/milestone-3d1/runtime-requirements.txt
& $uvExecutable --no-config pip install --offline --no-deps --python tmp/milestone-3d1/wheel/Scripts/python.exe tmp/milestone-3d1/dist/travel_concierge_backend-0.1.0-py3-none-any.whl
& $uvExecutable --no-config pip check --python tmp/milestone-3d1/wheel/Scripts/python.exe
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 automation/codegen/export_openapi.py --output tmp/milestone-3d1/openapi.json
~~~

Dependency health: 38 editable distributions / 28 installed-wheel distributions.
The fresh wheel's 39 entries include 35 source/resource payloads, all byte-equal
to source and installed files. No tests/secrets/development artifacts are included.

From outside checkout, working directory
C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-cGGH9G/milestone-3d1-packaging:

~~~powershell
$repoDirectory = 'C:/Users/VaVa/Desktop/travel-concierge-ai'
& "$repoDirectory/tmp/milestone-3d1/editable/Scripts/python.exe" -I -B -X utf8 "$repoDirectory/automation/validation/verify_python_package.py" --wheel "$repoDirectory/tmp/milestone-3d1/dist/travel_concierge_backend-0.1.0-py3-none-any.whl" --smoke
& "$repoDirectory/tmp/milestone-3d1/wheel/Scripts/python.exe" -I -B -X utf8 "$repoDirectory/automation/validation/verify_python_package.py" --wheel "$repoDirectory/tmp/milestone-3d1/dist/travel_concierge_backend-0.1.0-py3-none-any.whl" --require-wheel-install --smoke
~~~

Both exited 0: five roots, 31 modules, four migration assets, head 20261201_0001,
zero import-time application configuration reads/network/database construction.
Startup/cleanup pass, liveness 200, default fail-closed readiness 503.
A separate installed-wheel smoke used generated in-memory RSA signing material,
verified the signature/exact scope, rejected ID-token substitution and prohibited
network/process work. It exited 0 and imported the installed site-packages module.
Sanitized evidence: packaging-results.json and wheel-identity-smoke.json.

## Complete proposed source inventory

| Status | File |
| --- | --- |
| Modified | [README.md](../../README.md) |
| Modified | [pyproject.toml](../../pyproject.toml) |
| Modified | [uv.lock](../../uv.lock) |
| Modified | [security initializer](../../packages/security/__init__.py) |
| Modified | [API dependencies](../../services/api/app/api/dependencies.py) |
| Modified | [HTTP error projection](../../services/api/app/middleware/errors.py) |
| Added | [offline identity module](../../packages/security/identity.py) |
| Added | [identity tests](../../tests/unit/test_identity.py) |
| Added | [exact API identity contract](../development/API_IDENTITY_BOUNDARY.md) |
| Added | [this baseline](MILESTONE_3D1_BASELINE.md) |

Ignored evaluation records, wheels, reports, fresh environments, generated build/
egg-info output and cache updates are not proposed source. Original failed/recovery
evidence was retained, not overwritten to claim success.

## Remaining limitations and owner gate

- Synthetic Keycloak-shaped profile only: no actual issuer/client/mapper or real
  Keycloak interoperability, TLS, browser, runtime JWKS/rotation or provider outage
  integration evidence. No claim of full identity or production readiness.
- No BFF/session/refresh/logout, account bootstrap/persistence, ownership enforcement,
  delegation, booking/payment, migration, database or frontend implementation.
  Existing synthetic trip routes remain unauthenticated by explicit instruction.
- Approved local copied-token replay limitation remains. Five-minute claim lifetime
  and bounded verification allowance are not immediate revocation.
- A future key provider is trusted bounded configuration; network timeouts/cache/
  rotation need separate design and authorization. Current static lookup has no I/O.
- Old environments are deliberately not updated; use the new locked checkpoint
  environments for the changed source. No alternate library or unrelated upgrade.
- PyPI advisory lists/hash checks are limited evidence; no independent full audit.
  Existing HTTPX warning and historical stale-lock limitation remain unchanged.
- All 17 OPEN rows and accepted provider/packaging/product decision boundaries remain.
  No staging/commit/push/merge/PR or checkpoint 3D.2/3E/3F/3G action is authorized here.

Final repository/preservation checks are recorded below after execution.

## Final repository and preservation checks

Executed the foundation validator: exit **0**; **143** blueprint directories,
**9** required documents, **671** local Markdown links, **25** ignore protections,
**218** Git-visible files, six credential-pattern groups with no candidate found.
This is limited pattern detection, not a guarantee that all secrets are absent.

Executed working/staged Git whitespace checks: exit **0**. New source files were
also inspected for trailing whitespace/newline termination. Git emits the normal
core.autocrlf warning for the uv-generated LF lockfile; source bytes were not
rewritten to silence it and nothing was staged.

Preservation audit: **208** original files unchanged; exactly **6** originals
modified and **4** new files (the complete ten-file inventory above), no deletion.
All **12,354** protected-environment files retain their starting hashes.
The original revision, database/API trip/domain/shared source, frontend and npm
lock, original tests, Foundation/17 OPEN register rows and historical reports
remain unchanged. Database/container contents were not queried; no Docker/SQL/
provider resource command occurred. Retained data was not a test target.

All 33 old registry-package records and all 34 existing entry versions remain.
The index bytes match preflight; no staged files, conflicts, commit, push, merge,
PR or branch change. Final branch/HEAD equal preflight. No later checkpoint work.

~~~powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git --no-optional-locks diff --check
git --no-optional-locks diff --cached --check
git --no-optional-locks status --short --untracked-files=all
~~~

Exact local source hashes/status and preservation results are retained separately
under ignored tmp/milestone-3d1/source-final-v2.json and preservation-audit.json.
The earlier source-final.json is retained; v2 records only the expected test and
baseline-documentation delta from the final ephemeral-fixture review.
Stop for independent owner review; no Git publication is authorized.

## Final audit qualification closure - 2026-12-08

The independent source/security audit reported no confirmed blocking defect and
independently reran the final implementation's 340 offline tests successfully.
The owner subsequently confirmed the local API claim lifetime maximum of
300 seconds, maximum clock allowance of 30 seconds, and the separate nature of
future Next.js BFF browser-session expiry. This is not a production-policy
change or permission to implement browser authentication or later checkpoints.

This closure changes only tests/unit/test_identity.py, the API identity contract
and this report. The verifier, API dependencies, error handlers, scopes and all
existing endpoint behavior remain unchanged. The original execution history
above is retained, not rewritten as if it included this later verification.

Added 13 parameterized regression cases using real in-memory RSA signatures and
a controlled verification clock. The signed dates remain fixed:
iat = nbf = T and exp = T + 300. At allowance 30, offsets -31/-30/-29 prove
early rejection/equality acceptance/inside acceptance; 0/299/300 prove issuance
and nominal-expiry behavior; 329/330/331 prove expiry tolerance and rejection at
and beyond equality. At allowance zero, offsets -1/0/299/300 prove the default
unextended boundaries. Rejections assert their intended temporal/expiry reason;
accepted principals retain their exact dates and business permission.

The 30-second case permits [T - 30, T + 330), a constructed 360-second
verification-clock envelope, not a 360-second exp - iat lifetime, refreshed
token or extended browser session. Default zero allowance permits [T, T + 300).
The owner-confirmed distinctions are documented in the API identity contract.

Executed with the existing isolated Python 3.11.9 environment, no installation:
**13 passed, 142 deselected**, one pre-existing Starlette/HTTPX warning, **1.28s**.
The complete offline regression then reported **353 passed**, no failures/skips,
one identical warning, **16.18s**: 155 identity cases plus 198 existing cases.
These are new closure results, not a replacement for the historical 340-test run.

Exact commands (all exited 0):

~~~powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTEST_ADDOPTS = '-p no:cacheprovider'
$closureDirectory = 'C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-pqmtz7/milestone-3d1-qualification-closure'
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest tests/unit/test_identity.py -q --tb=short --show-capture=no -k maximum_claim_lifetime_combined_clock_boundaries --basetemp "$closureDirectory/focused-temp" --junitxml "$closureDirectory/focused-tests.xml"
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp "$closureDirectory/regression-temp" --junitxml "$closureDirectory/offline-tests.xml"
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 automation/codegen/export_openapi.py --output "$closureDirectory/openapi.json"
~~~

The fresh offline OpenAPI export equals both the saved 3D.1 and 3C exports:
SHA-256 b7b21f7d349610404317513a48ace6d91d1188559ea51348bdad0f90b98eb4d0.
All four original paths and deliberately unauthenticated synthetic trip contracts
remain. Export constructs schema metadata without starting a service.

The original source-final-v2.json and all earlier evidence are retained unchanged.
The separate external closure directory records preflight hashes, test reports,
the fresh OpenAPI export and the expected three-file preservation delta; it is
not part of the proposed source inventory. No dependency, verifier or production
behavior is changed. No Keycloak/PostgreSQL/Docker, account, migration, BFF,
staging, commit, push, merge or later-checkpoint operation is authorized or run.
Real provider interoperability, browser-session implementation and production
readiness remain unverified and separately gated.

Closure static checks also exited 0: foundation validator (143 directories,
9 required documents, 672 Markdown links, 25 ignore protections,
218 Git-visible files and six limited credential-pattern groups),
git diff --check and git diff --cached --check. The unchanged uv.lock
retains its pre-existing LF-to-CRLF Git warning; nothing was staged.
