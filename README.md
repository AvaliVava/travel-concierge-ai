# Travel Concierge AI

An AI-assisted travel concierge project for travellers and people arranging travel
on their behalf. The intended product connects sourced flight and accommodation
research, itineraries, delegated review, and eventually authorized transactions
and post-booking support. These are planned capabilities.

The authoritative source for this foundation task is the
[Foundation Specification v1.0](docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md).
The owner [approved the initial foundation on 2026-11-10](docs/decisions/2026-11-10-foundation-approval.md).
The owner also accepted [ADR-0002](docs/decisions/ADR-0002-python-api-database-conventions.md)
and the revised Milestone 2 design on 2026-11-10. OPEN-14's Python API/database
portion is decided; frontend/worker and other packaging concerns remain open.
The other 16 decisions, supplier access, production security/sizing and financial
operations remain unresolved or separately gated.

## Current status

Checkpoint 2B was independently reviewed and accepted for progression; its
evidence remains in the [2B baseline](docs/engineering-log/MILESTONE_2B_BASELINE.md).
Checkpoint 2C's local PostgreSQL environment is accepted for progression; its
[baseline](docs/engineering-log/MILESTONE_2C_BASELINE.md) remains historical.
Checkpoint 2D's synthetic schema, migrations, POST/GET and readiness passed
independent review; its [baseline](docs/engineering-log/MILESTONE_2D_BASELINE.md)
is preserved. Checkpoint 2E adds commit/rollback/failure and isolation tests,
with one narrow missing-schema error correction. The
[2E baseline](docs/engineering-log/MILESTONE_2E_BASELINE.md) records 194 offline
passes and two 28-test live runs, pending independent review. 2F remains pending. The
[foundation baseline](docs/engineering-log/FOUNDATION_BASELINE.md) is historical.

| Area | Lifecycle status | Evidence / limitation |
| --- | --- | --- |
| Repository foundation | `implemented`; static checks recorded separately | Directories and documentation are not functioning features |
| API foundation and Python packaging | `implemented`; installed-package checks recorded | Factory/settings, liveness, request IDs/errors and lazy resources; real readiness requires the exact migrated schema |
| Local PostgreSQL environment | `implemented`; C1 connectivity verified | Existing owned loopback-only container/volume and roles retained |
| Synthetic draft persistence and migrations | `implemented`; D1-D5 locally verified | One three-field table, explicit grants and POST/GET; only allocated test databases migrated, development remains unmigrated/503 |
| Web/admin apps, agents, tools and identity | `planned` | No implementation or authentication/ownership enforcement |
| Supplier integrations, approvals, booking, payment, refunds | `planned` | No credentials, provider contracts, or working integrations established |
| Python tests | 2E offline and two fresh PostgreSQL suites pass | Independent commits, rollback/constraints, schema/outage/pool/timeout faults and reversed-order isolation; local evidence only |
| AI evaluations, CI/CD and cloud deployment | `planned` | No evaluation datasets, running workflows or cloud configuration |
| Production capabilities | No `production_ready` capabilities | Release, operational, commercial, and security gates remain outstanding |

Use `planned`, `in_progress`, `implemented`, `verified`, and `production_ready`
truthfully. `verified` requires observed evidence for a specific claim;
`production_ready` requires the release criteria in the specification.

## Architecture and technology direction

A modular monorepo contains separately deployed customer/admin frontends and
three intended backend roles: API, agent worker, and background worker.
Agents recommend and prepare; deterministic domain and security services enforce
permissions, current offers, transaction rules, and reconciliation. PostgreSQL
will own business state; workflow checkpoints will only preserve agent continuity.

| Location | Intended responsibility |
| --- | --- |
| [apps/](apps/) | Customer Next.js app and admin app |
| [services/](services/) | FastAPI API process, AI/agent worker, background worker |
| [packages/](packages/) | Agents, orchestration, LLM access, tools, MCP, provider adapters, domain, security, retrieval, observability, shared contracts |
| [database/](database/) | Models, migrations, repositories, safe seeds |
| [tests/](tests/) / [evaluations/](evaluations/) | Software verification and measured AI quality |
| [infrastructure/](infrastructure/) / [.github/workflows/](.github/workflows/) | Local PostgreSQL Compose; cloud and delivery workflows remain deferred |
| [docs/](docs/) / [specs/](specs/) | Engineering documentation and future reviewable requirements |
| [automation/](automation/) | Safe development utilities; no provisioning |

Agreed directions include Next.js/React/TypeScript, Python/FastAPI/Pydantic,
LangGraph, controlled MCP plus internal APIs, PostgreSQL/SQLAlchemy/Alembic,
Docker/Compose, Terraform, GitHub Actions, and OpenTelemetry. Provider SDK choices
and optional LiteLLM remain open. AWS services, a PostgreSQL checkpoint saver,
and tracing providers are proposed; Redis is optional and retrieval is deferred.
See the [system overview](docs/architecture/SYSTEM_OVERVIEW.md) for exact statuses.

## Local setup and validation

Use the [local setup guide](docs/development/LOCAL_SETUP.md) for an isolated uv
environment, locked installation, offline tests and wheel checks. Do not replace
an existing virtual environment. No PostgreSQL container is needed for 2B.
From the repository in PowerShell:

```powershell
& .\automation\validation\Test-RepositoryFoundation.ps1
git diff --check
git status --short --untracked-files=all
```

The validator checks structure, documentation links, ignore protections, and
common credential patterns using local files and Git. It does not test product
behavior or guarantee that all secrets can be detected. Application behavior is
checked by the separate offline suite; external integrations remain unverified.

## Planned sequence

1. Repository foundation and automation.
2. API and local database.
3. Frontend and identity.
4. Core agent orchestration.
5. Travel tools and suppliers.
6. AI quality, safety, and evaluation.
7. Delegation and approval.
8. Sandbox booking and payment.
9. Cloud staging.
10. Operational readiness.
11. Controlled live release.

The specification defines the gates, not a delivery calendar. Exact MVP scope,
providers, transaction design, markets, compliance, performance targets, package
conventions outside the accepted Python API/database scope, and release policy
remain open. All 17 decision identifiers and source
discrepancies appear in [known limitations](docs/limitations/KNOWN_LIMITATIONS.md).

Read [AGENTS.md](AGENTS.md) before substantial agent changes and
[CONTRIBUTING.md](CONTRIBUTING.md) before contributing. The project is private
initially; public release timing and a license remain undecided. Never include
personal traveller information or secrets in documentation, fixtures, or traces.
