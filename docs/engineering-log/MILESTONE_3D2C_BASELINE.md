# Milestone 3D.2c - bounded offline OIDC protocol/controllers

Recorded: 2026-12-17. **Offline implementation verified; independent review pending.**
There are no enabled repository authentication routes. This is not full 3D.2c
route activation, real Keycloak acceptance or production readiness.

Authority: the owner's explicit bounded 3D.2c implementation instruction supplied
after the completed readiness assessment. Governing sources are the entire
[Foundation](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[ADR-0003](../decisions/ADR-0003-frontend-and-local-identity-conventions.md),
[3D.1 contract](../development/API_IDENTITY_BOUNDARY.md), accepted
[3D.2a session contract](../development/BFF_SESSION_FOUNDATION.md), and
[3D.2b transaction contract](../development/OIDC_TRANSACTION_SECURITY.md).
Historical scope statements are preserved, not rewritten as current restrictions.
L1/L2 and A1/A2 remain in their original qualification-closure records.

## Verified starting baseline

- Origin: https://github.com/AvaliVava/travel-concierge-ai.git.
- Branch: feat/milestone-3d2c-oidc-routes.
- HEAD: 5c5660062d3b74b58b5a33fdac613a35262c7af7, PR #6 merge.
- Exactly 235 tracked files, clean tree/index, no conflicts or unexpected files.
- Starting index SHA256: 55c669e6b2b1e03e9b71c1c100c4e814fdffffd9634f25753d8b9e1e65074a55.
- Foundation SHA256: 587a67264e5de587a2e74cd382101f68e15d4c400e70b49f9ead0cd879ec1ac6.
- Compared all 19,932 files across eight protected Python/Node environments to
  their preserved hashes; checked 219 selected earlier direct evidence records.
- Existing pinned Node 26.14.0, npm 11.21.3 and Python 3.11.9 observed. No global
  installation, protected environment or old evidence was used as a write target.

New ignored evidence is under tmp/milestone-3d2c. Source/dependency verification
copy: C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TQVKEZ/d2c/w.
Only Git-visible source and preserved package files were copied; no local .env
or real credential file. Starting snapshots are not overwritten by final records.

## Exact implementation inventory

Three modified files:

1. [apps/web/package.json](../../apps/web/package.json): exact openid-client requirement;
   npm also reordered the existing jose property without changing its version.
2. [package-lock.json](../../package-lock.json): resolver-generated minimal graph delta.
3. [inert.test.ts](../../apps/web/tests/server/inert.test.ts): guarded fresh imports
   extended from six modules to eleven, with the two new real library dependencies.

Twelve new files:

1. [oidc-config.server.ts](../../apps/web/src/lib/auth/oidc-config.server.ts).
2. [oidc-client.server.ts](../../apps/web/src/lib/auth/oidc-client.server.ts).
3. [auth-http.server.ts](../../apps/web/src/lib/auth/auth-http.server.ts).
4. [auth-runtime.server.ts](../../apps/web/src/lib/auth/auth-runtime.server.ts).
5. [auth-handlers.server.ts](../../apps/web/src/lib/auth/auth-handlers.server.ts).
6. [oidc-client.test.ts](../../apps/web/tests/server/oidc-client.test.ts): 47 cases.
7. [auth-handlers.test.ts](../../apps/web/tests/server/auth-handlers.test.ts): 34 cases.
8. [auth-runtime.test.ts](../../apps/web/tests/server/auth-runtime.test.ts): 11 cases.
9. [auth-http.test.ts](../../apps/web/tests/server/auth-http.test.ts): six cases.
10. [oidc-provider.ts](../../apps/web/tests/server/fixtures/oidc-provider.ts): in-memory
    provider with actual signed ID tokens, Basic authentication and PKCE verification.
11. [OIDC_AUTHENTICATION_ROUTES.md](../development/OIDC_AUTHENTICATION_ROUTES.md).
12. This baseline.

No Route Handler, page, middleware, database file, Python source, accepted session
or transaction implementation, prior baseline or OPEN register changed.

## Dependency resolution and compatibility evidence

Resolution ran in a new ignored workspace using unmodified copies of the accepted
manifest/lock, exact openid-client@6.9.1, no broad upgrade/force/peer-bypass flags,
official registry, explicit empty npm user/global config and disabled audit notifier.
The existing installed package graph was copied/hash-checked into a fresh external
verification copy; only the two independently verified new tarballs were extracted.
No protected node_modules was installed into. No fresh full npm ci is claimed here.

Lock entries: **330 -> 332**. Every existing package version/record is unchanged
apart from the workspace's added requirement. No removed package or unexpected
version change. Existing jose 6.3.1 satisfies the client's ^6.2.18 requirement.

| Package | New version | License | Official dist integrity |
| --- | --- | --- | --- |
| openid-client | 6.9.1 | MIT | sha512-wysSRjtNRRpu1S/HCVaQ7LRPSNc42lhS1szB1SihVTcA2kAarpzKyvAd+sjFX41ky7iDblGerORC8ASwpt3zqA== |
| oauth4webapi | 3.8.9 | MIT | sha512-gyn4jpaxyYFm1epl3mwqc1sFShLjT9eq/63JW+Nvk286Lz6FC72pVv/SyhJHxo+sQiHEcjIHs4TtFKX/+Md07A== |

Metadata and tarball URLs were only official registry.npmjs.org endpoints, including
the bulk-advisory endpoint. Tarball bytes match both official metadata and candidate
lock integrity. Registry advisory response for these two exact versions was {}:
limited available-advisory evidence, not a comprehensive audit/provenance guarantee.
No GitHub/provider application service was contacted. Package funding URLs in
registry metadata are data, not contacted endpoints.

Old lock SHA256: e4733b63553881e740cffab10edbe47229fdfc915f99501396f1cc283b47e7ef.
New lock SHA256: 3ad3eb51c1cdd1c81f9164fa083102945435f55fd5503886e2ace59b89275fbf.
Node ESM smoke, TypeScript 5.9.3 checks and Next 16.5.0 server-import builds passed
before adopting the candidate. Actual exact-version declarations/implementation
were inspected, including enableNonRepudiationChecks and Basic authentication.

## Implemented security contract

Exact public/private interfaces and limits are in the
[development contract](../development/OIDC_AUTHENTICATION_ROUTES.md).

- Injected trusted metadata only, exact issuer/client/callback and same-issuer-origin
  endpoints; no import-time discovery or external transport fallback.
- Code flow, state/nonce/S256 from the existing manager, openid only, explicit
  confidential Basic authentication and mandatory RS256 ID-token signature checks.
- Exact response issuer, required signed identity/time/nonce claims, single BFF
  audience, strict present azp, zero clock tolerance. Do not apply API token purpose
  or maximum claim lifetime to an ID token. Existing session duration stays 300s.
- Store consumption precedes exchange; no restore/retry after uncertain/failing
  processing. No untrusted identity, account, business permission or token forwarding.
- Identity-only JWE unchanged; fresh session ID/CSRF, fixed redirects, no-store,
  no-referrer, sanitized errors and no controller logging.
- Five-second operation and ten-second total limits, 64 KiB bounded response reads,
  exact outbound endpoints, no redirects and at most four concurrent exchanges.
- Duplicate-aware bounded inputs, exact POST Origin/CSRF and cookie metadata.
  Callback never clears a newer fixed-name transaction cookie.
- Explicit runtime owner, no singleton/reconfiguration/default clock or per-request
  store. Independent-process, restart, expiry, shutdown and concurrency tests.

## Actual verification results

| Check | Actual result and retained record |
| --- | --- |
| Complete server suite | **356 passed**, zero failures/skips, server-verified.xml; 98 new + 258 existing |
| New OIDC client tests | 47 passed in complete server run |
| New handler tests | 34 passed |
| New runtime tests | 11 passed, including independent Node child process |
| New local HTTP bridge tests | Six passed |
| Existing component regressions | **16 passed**, component-final.xml |
| Existing Python offline regressions | **353 passed**, python-regressions.xml; one unchanged Starlette/HTTPX deprecation warning |
| Strict typecheck | typecheck-verified.json, exit 0 |
| ESLint | lint-verified.json, exit 0, no warnings |
| Normal production build | build-verified.json, exit 0; original seven routes only |
| Real Client Component import | expected exit 1, explicit server-only diagnostics; probe removed |
| Server imports | compatibility build and actual disposable Next route builds, exit 0; fresh guarded import tests cover eleven modules |

The actual backend and synthetic trip endpoints/OpenAPI declarations are unchanged.
Python tests ran with the existing isolated interpreter, bytecode/cache writes
disabled and a fresh basetemp outside checkout. No live PostgreSQL test was run.

Exact command forms (full absolute command/cwd/exit/log/JUnit records retained):

```powershell
# From repository; this new ignored helper preserves earlier evidence:
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c/check.py preflight
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c/check.py resolve
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c/check.py metadata
# Resolver's actual npm command, in copied dependency-evaluation:
& $node $npmCli install openid-client@6.9.1 --workspace @travel-concierge/web --save-exact --package-lock-only --ignore-scripts --no-audit --no-fund --update-notifier=false --registry=https://registry.npmjs.org
# From the isolated copy apps/web:
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.server.config.ts --reporter=default --reporter=junit --outputFile=$out/server-verified.xml
& $node ../../node_modules/vitest/vitest.mjs run --config vitest.config.ts --reporter=default --reporter=junit --outputFile=$out/component-final.xml
# From isolated copy root:
& $node $npmCli run typecheck
& $node $npmCli run lint
& $node $npmCli run build
# Existing Python, process environment disables bytecode and pytest cache:
& .\tmp\milestone-3d1\editable\Scripts\python.exe -B -X utf8 -m pytest -q --tb=short --show-capture=no --basetemp C:/Users/VaVa/AppData/Local/Temp/vscode-agent-codex-sandbox-TQVKEZ/d2c/python-tests --junitxml tmp/milestone-3d2c/python-regressions.xml
```

## Negative-test quality and controlled mutations

Provider fixtures perform real code/client/redirect/PKCE checks and real RSA signing;
signature verification is not mocked to succeed. The timeout test delays a real
verified signature result. Critical negatives first complete a valid flow, vary
only their target, assert exact HTTP/cookie/exchange/lifecycle outcomes and exercise
valid controls. Foreign-context fixtures have valid provider codes/nonce/PKCE, so
an unrelated invalid grant cannot mask context enforcement. Nonce round-trip and
L2/A2 history are preserved rather than replaced with expected-exception counts.

**18 valid final mutation variants: 16 detected, two protective controls.** These
were run only in the disposable copy; source and copied library bytes restored.

| Mutation | Result |
| --- | --- |
| Remove terminal write, permitting exchange while pending | Assertion failures: ordering/replay/concurrency |
| Remove effective expiry | Intended deadline assertion failure |
| Remove browser binding | Intended wrong-binding assertion failure |
| Remove store + adapter context comparisons | Four intended foreign-context failures |
| Replace stored nonce with verifier | Valid cryptographic flow fails for corrupted nonce association |
| Disable signature verification | Wrong-key signed token accepted; intended assertion failure |
| Remove only application issuer check | Pass: library still rejects, protective control |
| Remove library + application issuer checks | Intended issuer assertion failure |
| Remove only application audience check | Pass: library still rejects, protective control |
| Remove library + application audience checks | Intended audience assertion failure |
| Remove present azp check | Intended authorized-party assertion failure |
| Remove library nonce check only | Helper still rejects, but 400 instead of required 502; primary-guard regression detected |
| Remove library + application nonce comparisons | Intended wrong-nonce assertion failure |
| Remove CSRF validation | Intended logout rejection assertion failure |
| Remove Origin validation | Intended foreign-Origin assertion failure |
| Lose duplicate-param enforcement | Intended pre-exchange parsing/lifecycle assertion failure; library is a later defense |
| Accept query destination + select it for redirect | Intended unsafe-redirect assertion failure, valid baseline preserved |
| Remove explicit local bridge Host check | Intended Host rejection assertion failure |

All detected final mutations failed with AssertionError, not syntax/type/import
or setup errors. Full suite then passed against restored source. The final
mutation-results-final.json supersedes, without overwriting, an early unsafe-redirect
experiment that broke all redirects and thus its own valid baseline. That early
experiment is **not** valid isolated evidence; the replacement changes only the
unsafe-query path and preserves the control. Prior records remain for review.

## Actual Next ownership probe, discovery and limits

Only a disposable external copy temporarily contained a single auth/[action]
Node route, backed by the real factories and in-memory synthetic provider. No
actual provider redirects were followed. Each service bound IPv4 loopback on a
newly selected free port; cleanup targeted only its recorded process tree.

Initial dev readiness loop failed; its cleanup assertion also failed and retained
no complete first server log or cleanup diagnostic. The exact first cleanup cause
is unestablished, not proved to be a source defect. A subsequent run recorded/cleaned its
processes correctly. Both dev and start then revealed HTTP 400: Next request.url
origin was localhost while configured origin and Host were 127.0.0.1. No source
guard was weakened to accept arbitrary hosts. The explicit local bridge now
handles only that observed representation with exact Host/port/profile checks.
Its unit tests retain Origin rejection and reject foreign targets/HTTPS opt-in.

The corrected probes recorded:

| Mode | Loopback port | First serving PID | Restart serving PID | Flow results |
| --- | --- | --- | --- | --- |
| next dev | 49980 | 18156 | 3196 | login/callback same owner; success 303; replay 400; competing callbacks 303/400; pending callback after restart 400, no session |
| next start | 49994 | 20828 | 4184 | Same results, new owner and PID after restart |

Owner IDs, commands, distinct process identities and cleanup evidence are in
runtime-next-probes-normalized.json and attempt4 process/cleanup records. Exactly
two exchanges occurred per original owner: the ordinary successful flow and the
one winning concurrent flow. Independent Node child tests use identical trusted
context but cannot consume the parent's record, without claiming shared storage.
Probe clocks are controlled fixtures, not a real browser timing/SLO measurement.

**Observed activation blocker:** default development request logs included synthetic
callback query secrets (six recorded value matches). Persisted logs are sanitized;
no real credentials were used. The start probe had zero observed matches. A reviewed
framework/proxy/access-log suppression policy is required before real provider
traffic; controller redaction is not enough. Existing Next config was not changed.

These tests demonstrate only the explicit injected owner and representative single
catch-all/process topology. They do not prove arbitrary separate route bundles,
hot-reload continuity, worker/replica sharing or serverless replay prevention. No
real repository route owner/registry is installed. **Actual route wiring awaits
independent review, a selected supported topology and subsequent owner approval.**
Do not introduce Redis, SQL storage or a new session format to bypass that gate.

## Failures encountered and bounded corrections

1. Strict RequestInit typing rejected optional undefined/ArrayBufferLike bodies.
   Omit absent bodies and copy Uint8Array into an ArrayBuffer; no compiler relaxation.
2. Initial happy path returned 502 because the mock provider compared an encoded
   Basic credential string directly. Exact-version library inspection confirmed
   OAuth form encoding; fixture now decodes credentials correctly. Body parsing
   uses the Request API. No authentication check was removed.
3. Per-operation abort errors were wrapped by the library and initially projected
   as 502. Explicit timeout flags preserve 504. Unexpected trusted transport errors
   similarly need a separate redacted 500 boundary. Targeted tests now pass.
4. Initial lint failures identified unused imports and caught-native-error handling.
   Removed unused imports; an explicit fixed-text internal error class intentionally
   retains no secret-bearing raw cause. No lint rule disabled.
5. Initial Next target mismatch, incomplete cleanup diagnostics and the superseded redirect mutation
   are retained above. They are not presented as successful evidence.

## Remaining gates and completion assessment

The approved **offline protocol/controller subset is implemented and verified**,
ready for independent source/security/test-quality review. The complete live-route
checkpoint is not declared finished. No owner approval is inferred from these tests.

Unchanged limitations: copied-cookie replay, local-only HTTP transport, one current
browser binding, unsupported overlapping login/logout, no global logout fence,
no persistent token retention, no automatic refresh, accounts/ownership later,
no production identity or delegated authority. Host-only cookies are not port-isolated.
Network/resource cancellation depends on the injected transport and responsive
event loop; slow-client/server and edge rate-limit policies remain to be reviewed.

No PostgreSQL/Docker/cloud/provider resources were accessed, no migration run,
and no booking/payment/account operation implemented. Python contracts, original
migration 20261201_0001, accepted security primitives, frontend pages and all 17
OPEN identifiers remain protected. Local disposable Next services were only
synthetic test probes. No staging, commit, push, PR, merge or 3D.2d work.

Final static and preservation results are retained separately under the new
task-local evidence directory; no earlier baseline or snapshot is overwritten.

## Final static verification and handoff snapshot

Executed `powershell -NoProfile -ExecutionPolicy Bypass -File automation/validation/Test-RepositoryFoundation.ps1`:
exit 0; 143 directories, nine required documents, 750 local Markdown links,
25 ignore protections and 247 Git-visible files checked. Six limited credential
pattern groups reported no candidate; this is not a comprehensive secret audit.
Both `git --no-optional-locks diff --check` and
`git --no-optional-locks diff --cached --check` returned exit 0; new files were
also checked for whitespace. Git status is exactly three modified/twelve new,
nothing staged, no conflicts; branch/HEAD/index unchanged.

preservation-final.json verifies 232 original files unchanged, only the three
approved modifications, twelve new files, all 19,932 protected environment files
and 219 prior evidence records unchanged. The two extracted new distributions
match their verified official tarball bytes after all disposable mutations.
103 final browser/prerender text assets contain neither selected synthetic
provider diagnostic nor refresh-token markers; this is deliberately limited
coverage, not proof about every possible credential or runtime data flow.

Recorded loopback ports had no remaining listeners; a final process query found
no Next server or workspace-matching probe Node process. No unrelated process
was stopped. Temporary auth/client-import probes were removed from the external
copy before the normal build; the repository never contained those routes.

This final documentation continuation is recorded as an expected baseline-only
delta in documentation-delta.json. The earlier source-final.json and preservation
record are retained unchanged. The latest complete source inventory is
**tmp/milestone-3d2c/source-final-after-documentation.json**; code/test bytes still
match the independently executed isolated copy. Do not overwrite either snapshot
to conceal future changes. Stop for independent review, without Git publication.

## Independent audit qualification closure - 2026-12-19

Authority: the owner's bounded correction task for **3D2c-A1, 3D2c-A2 and
3D2c-A3** only. The independent verdict was ACCEPT WITH QUALIFICATIONS, with
three Low findings and no confirmed authentication bypass. The original report,
implementation evidence, snapshots and preceding baseline text remain historical
records; this section does not replace their results or claim their tests were
always sufficient. In particular, the earlier general negative-test-isolation
claim must be read with A2/A3 below.

### Starting state and correction inventory

Verified origin: AvaliVava/travel-concierge-ai; branch
`feat/milestone-3d2c-oidc-routes`; HEAD
`5c5660062d3b74b58b5a33fdac613a35262c7af7`. Exactly three modified/twelve new
Git-visible files, no staging or conflicts. All 247 hashes matched the final
implementation snapshot and independent audit preflight. Protected environment
and previous evidence checks passed before editing. Later owner authority, not
historical 3C-only restrictions, authorizes these corrections.

Only these five existing checkpoint files change relative to that audit:

- [OIDC adapter](../../apps/web/src/lib/auth/oidc-client.server.ts): A1 cleanup.
- [Provider fixture](../../apps/web/tests/server/fixtures/oidc-provider.ts): valid
  signed-response transformation hook and consistent test-only public JWK metadata.
- [OIDC tests](../../apps/web/tests/server/oidc-client.test.ts): A1/A2/A3 regressions.
- [Development contract](../development/OIDC_AUTHENTICATION_ROUTES.md): cleanup
  semantics and their limits, with no interface or signing-policy expansion.
- This baseline: appended traceable qualification evidence.

No new Git-visible file, manifest/lock change, route, session-codec change,
transaction-primitive change, Python change or migration is part of this closure.
New evidence is under ignored `tmp/milestone-3d2c-closure/`; the independent audit
workspace and original `tmp/milestone-3d2c/` evidence are preserved unchanged.

### 3D2c-A1 - early rejected response resources

Original finding: an excessive Content-Length correctly produced HTTP 502 but
left the response body uncancelled. Reader acquisition occurred after the header
checks, and cleanup only handled an acquired reader. Late responses arriving after
timeout had the same missing-resource-cleanup path. Impact: resource retention,
not a demonstrated identity bypass.

Correction: retain the received response and use an idempotent cancellation helper
for either its body or its acquired reader. Mark cancellation only once a resource
exists, so a late response can still be cancelled after the timeout's finally
block has already run. Cancel late arrivals before throwing the existing timeout.
Catch synchronous and asynchronous cleanup failures without changing the original
HTTP classification; do not drain rejected bodies or extend timers.

Eleven focused A1 cases cover excessive/invalid/negative/fractional/infinite/empty
Content-Length, redirect status and redirected metadata, synchronous/asynchronous
cleanup failures, and a response arriving after the operation deadline. Observable
streams have zero high-water mark: rejection asserts exactly one cancellation and
zero reads. Tests assert no session, consumed transaction, replay rejection without
another exchange, and a successful unrelated flow afterward. Cleanup failure
preserves 502; the late-arrival case preserves 504. Cancellation is best effort,
not a guarantee against a transport or stream that refuses to cooperate.

Red evidence before the adapter correction: 11 A1 cases failed with zero rather
than one cancellation; the new A2 declared-size cleanup assertion also failed.
The focused selection had 12 failures, eight passes and 347 intentionally filtered
tests. This was the expected defect reproduction, not a passing baseline claim.

Controlled mutation in the disposable copy: restrict cleanup to an acquired reader
again. All 11 A1 cases fail on their cancellation assertion, not on setup or token
validation. Corrected source is restored byte-for-byte afterward.

**Technical status: closure criteria satisfied; pending owner review.**

### 3D2c-A2 - isolated response-size enforcement

Original weakness: the declared-size fixture also contained an invalid token
response (`{}`); the streamed-size fixture was invalid JSON. The independent
auditor removed both size guards and those tests still passed for unrelated
reasons. This was insufficient evidence of size enforcement, not a demonstrated
production size-limit bypass.

Correction: transform the fixture's real signed token response only after its
code, client, redirect and PKCE checks succeed. Keep every claim, signing key and
signature valid. Append JSON trailing whitespace to obtain exact serialized byte
sizes, measured with Buffer.byteLength. The excessive declared-size case changes
only Content-Length, with a valid ordinary body. The malformed-JSON test remains
separate and is not counted as size-limit evidence.

Three A2 cases establish: 65536 bytes accepted; excessive declared length rejected
before a body read; 65537 streamed bytes rejected after the first chunk. Both
negative cases assert 502/authentication_failed, no session, exactly one stream
cancellation, terminal consumption, no second exchange on replay, and a valid
unrelated flow. The accepted case reads to completion and creates a normal
identity-only session.

Controlled combined mutation removes the declared-length and streamed-byte guards
only. Both corrected negative cases fail with **303 instead of 502**, proving the
response is otherwise acceptable and the assertions detect loss of the size
policy. No malformed JSON, cryptographic failure or fixture error masks the result.

**Technical status: closure criteria satisfied; pending owner review.**

### 3D2c-A3 - isolated signing algorithm policy

Original weakness: an RS512-signed fixture still advertised an RS256 public JWK.
Key selection therefore independently rejected it after the explicit algorithm
policy was weakened. The original passing rejection did not prove that policy.
The independent auditor separately confirmed production rejects an otherwise-valid
alternative; this was test quality, not a production encryption/signature bypass.

Correction is test-only: the synthetic JWKS advertises its actual signing
algorithm. The dedicated RS512 case independently imports that public JWK and uses
jose.jwtVerify with RS512 to verify the real signature, issuer, audience and time,
then checks the complete expected claims including the original issued nonce.
Only then does the application reject the response with 502, without a session or
transaction restoration. An ordinary RS256 control succeeds before and afterward.
Neither private test keys nor tokens are written to committed fixtures.

The application's RS256-only policy remains unchanged. Its three redundant policy
layers are issuer signing-algorithm metadata supplied to the library, explicit
client signing algorithm, and the application protected-header check. An isolated
combined mutation permits RS512 at those layers in the disposable copy only.
The corrected test then fails with **303 instead of 502**, with independent
cryptographic verification still succeeding. The mutation is restored; no test or
production policy is relaxed to obtain a green result.

**Technical status: closure criteria satisfied; pending owner review.**

### Executed verification and retained diagnostics

Pinned tools: Node 26.14.0, npm 11.21.3, Python 3.11.9; Next 16.5.0, Vitest 5.1.2,
jose 6.3.1, openid-client 6.9.1 and oauth4webapi 3.8.9 unchanged. Dependencies were
copied with byte/hash checks from the preserved independent audit workspace into
an isolated ignored verification copy. No installation, upgrade or registry access.

| Check | Actual result |
| --- | --- |
| Focused post-correction selection | 20 passed: 15 closure cases plus five matching earlier A1/A2 regressions; 347 filtered |
| Full server suite after mutations restored | 367 passed, zero skipped; OIDC test file 58 passed |
| Frontend component suite | 16 passed, zero skipped |
| Python offline regressions, external basetemp | 353 passed, zero skipped; one pre-existing Starlette/HTTPX deprecation warning |
| Strict TypeScript check | Exit 0 |
| ESLint, max warnings zero | Exit 0 |
| Normal production build after removing import probe | Exit 0; existing application route inventory unchanged |
| Server-only client-import probe | Expected build exit 1 with server-only Client Component diagnostics; probe removed |
| Three disposable mutations | Expected exit 1: A1 11 assertions, A2 two assertions, A3 one assertion; no syntax/import/setup failures |

The first Python run used a basetemp inside the checkout: 352 passed, one failed
because the existing import test explicitly requires an external directory.
Correcting only the harness's basetemp produced the 353-pass result above. Both
records are retained; no application/test/environment change concealed the failure.

Executed command forms (full absolute command/cwd/exit, log and JUnit records are
retained in the new closure evidence directory):

```powershell
# Repository cwd; helper is ignored and never modifies historical evidence.
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py preflight
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py sync
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run server focused-before-correction 'A1 |A2 |A3 '
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run server focused-after-correction 'A1 |A2 |A3 '
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/mutate.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run server server-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run component components-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run python python-regressions-external
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run typecheck typecheck-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run lint lint-final
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/boundary.py
& .\tmp\milestone-3d1\editable\Scripts\python.exe -I -B -X utf8 tmp/milestone-3d2c-closure/check.py run build build-final
```

The focused run before correction deliberately executed against the old adapter
with the new fixture/tests. Subsequent runs used the corrected source. Every
mutation affected only the disposable copy and was restored before full suites.
The import probe existed only in that copy; no repository auth route was created.

### Preservation and remaining gates

The final closure snapshot and expected five-file delta are recorded separately
as source-final.json and preservation-final.json in the new closure evidence
directory. They do not overwrite the original implementation/audit snapshots.
Foundation/Markdown/credential-pattern checks and Git whitespace checks are run
after this documentation append. Preservation checks cover the other 242 source
files, all 17 unchanged OPEN rows, 433 original implementation evidence files,
the independent audit workspace, 219 earlier evidence records and 19,932 protected
environment files. No manifests, lockfiles, accepted security primitives, API
contracts, migrations or frontend routes are changed by this correction.

**Active Next.js authentication routes remain disabled.** Callback logging
exposure, production runtime ownership, cross-process limitations, browser/Keycloak
interoperability, copied-cookie replay and overlapping-flow limitations are not
closed by A1/A2/A3. No real provider/database/Docker service was accessed, and no
logging/deployment configuration, account, API forwarding or later-checkpoint work
was introduced. This is technical closure of three offline qualifications, not
completion of the full active-route checkpoint or production readiness.

Recommendation: submit this bounded closure for owner acceptance and independent
review before separately authorized Git staging. No staging, commit, push, PR or
merge was performed.
