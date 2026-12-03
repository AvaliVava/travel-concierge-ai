# Development automation

Source: [Foundation Specification v1.0](../docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
sections 8.1, 10, 12-15. Local foundation and Python package validation are implemented.

| Directory | Scope |
| --- | --- |
| [scaffolding/](scaffolding/) | Reserved for later reviewed scaffold helpers; empty |
| [codegen/](codegen/) | Reserved for contract-driven generation after design; empty |
| [validation/](validation/) | Foundation/package verifiers and explicitly invoked 2E PostgreSQL test runner |
| [scripts/](scripts/) | Guarded local PostgreSQL 2C utility and explicit 2D disposable-database allocation |

Run from PowerShell with Git available:

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
```

The [validator](validation/Test-RepositoryFoundation.ps1) reads the canonical
specification's sections 8/8.1 to check every required directory. It checks
required documents, specification references and local Markdown links, empty
environment placeholders, Git visibility and ignore protections, and common
credential patterns in Git-visible files. It prints candidate locations without
secret values and returns nonzero on failure. It performs no writes, dependency
installation, network requests, provisioning, service startup, or financial action.

The credential check is a narrow local pattern scan, not a dedicated security
scanner or a guarantee that all secrets are absent. It omits ignored files, such
as the existing virtual environment and any local environment secrets. No
application tests, provider integrations, or deployment gates are exercised.

The [Python package verifier](validation/verify_python_package.py) inspects wheel
contents and imports installed modules from outside the checkout with Python
`-I`. It rejects import-time configuration reads, database resource construction,
threads and network I/O. Its optional in-process ASGI smoke check verifies
startup, liveness 200, default readiness 503 and cleanup, allowing only stdlib
event-loop socketpairs. Follow [local setup](../docs/development/LOCAL_SETUP.md)
for exact invocation; it installs nothing and starts no server/container.
It now verifies packaged migration resources and the single head/offline SQL.

Python API/database conventions are accepted in ADR-0002; OPEN-14 remains open
for other packaging concerns, and OPEN-17 remains open. Do not add
generators, bootstrap installers, CI success placeholders, deployment scripts,
or provider activation without an authorized design and task. Future automation
must validate inputs, preserve scope, and report actual failures.

The separately authorized [local PostgreSQL utility](scripts/local_postgres.py)
uses the explicit Desktop Linux context, private ignored credentials and exact
project/volume allocation labels. It refuses conflicting ports/resources, never
deletes data, and reports sanitized live SQL evidence. See
[local setup](../docs/development/LOCAL_SETUP.md) and the
[2C baseline](../docs/engineering-log/MILESTONE_2C_BASELINE.md). Its live commands
create/start only the owned local database; they are separate from offline tests.

The [2D allocation utility](scripts/allocate_test_database.py) requires a new
ignored directory, verifies the existing owned cluster, records allocation intent,
creates one allocator-owned empty database and uses the separate bootstrap
credential for its bounded handoff to the migration owner. It changes no role
membership and exposes no deletion/cleanup command. Credentials remain private;
interrupted allocations are retained for investigation. The packaged
[migration runner](../database/migration.py) verifies exact database/OID/owner/
marker and DDL-role identity before online work; all online commands require a
recorded disposable target. See the [2D baseline](../docs/engineering-log/MILESTONE_2D_BASELINE.md).

The [2E runner](validation/run_postgres_tests.py) requires a new ignored directory
below `tmp/milestone-2e`, verifies the existing cluster and calls the unchanged
allocator for separate application, migration and 2D-regression databases. It
runs the complete live collection sequentially in normal or exact reverse order,
records sanitized outcomes, and verifies zero final rows/connections. It never
deletes a database or changes Docker resources. Test fixtures remove only exact
synthetic row IDs in freshly verified allocations; existing 2D data is untouched.
Ordinary cases use outer transactions/savepoints; committed proofs use independent
connections and recreated applications. See the [2E baseline](../docs/engineering-log/MILESTONE_2E_BASELINE.md)
and [local setup](../docs/development/LOCAL_SETUP.md) before invoking live work.
