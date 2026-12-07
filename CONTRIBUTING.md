# Contributing

Read the complete [Foundation Specification v1.0](docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md)
and [agent instructions](AGENTS.md) before substantial work. The specification is
the [approved initial baseline as of 2026-11-10](docs/decisions/2026-11-10-foundation-approval.md).
The owner also accepted [ADR-0002](docs/decisions/ADR-0002-python-api-database-conventions.md)
and the revised Milestone 2 direction on 2026-11-10. OPEN-14's Python API/database
portion is decided. Milestone 2 merged through PR #2. The owner approved the
bounded 3B design and authorized only 3C static frontend work on 2026-12-05;
see [ADR-0003](docs/decisions/ADR-0003-frontend-and-local-identity-conventions.md).
All 17 OPEN identifiers remain, with limited local decisions recorded separately.
Historical checkpoint authorization statements remain in their original reports.
Authentication, identity setup, database operations, 3D-3G and production work
are not authorized. Supplier, worker packaging and release choices stay open.

## Change workflow

1. Define the objective, milestone, scope, acceptance criteria, and non-goals.
   Use reviewed feature/API/data/acceptance specifications when implementation begins.
2. Check the actual tree and authorized branch. Current 3C work uses
   `feat/milestone-3-frontend-identity`, created from the owner's verified main
   baseline. Do not stage, commit, push or open a PR. Historical checkpoint
   reports name their original branches and remain unchanged.
3. Preserve the modular monorepo and approved component boundaries. Surface
   contradictions and `OPEN` decisions before making choices that depend on them.
4. Implement only authorized work, with meaningful tests for behavior and
   deterministic mocks for failure paths. Avoid unrelated changes.
5. Run relevant checks and inspect source diffs, new files, secrets, and
   architectural implications. Record actual commands, results, failures, and
   verification gaps. Never report an unrun test as passed.
6. Update documentation, limitations, and engineering logs truthfully. Record
   important architectural decisions in dated ADRs with their real approval state.
7. When separately authorized, provide a reviewable PR with problem, behavior,
   scope, full changed-file inventory, validation evidence, and remaining risks.
   The owner approves merge and deployment. CI/CD gates and manual production
   approval policy remain OPEN-17; no release automation is configured now.

## Quality and evidence

Planned verification includes unit, integration, contract, end-to-end, security,
concurrency, resilience, and selected load tests. Include expired offers,
authorization failures, timeouts, duplicate events, and uncertain supplier outcomes
where relevant. The API foundation/offline regressions and focused real
PostgreSQL checks exist. The 2E suites cover independent commits, rollback,
faults and two fresh, sequential runs with reversed test order. See the
[2E baseline](docs/engineering-log/MILESTONE_2E_BASELINE.md).
Before fixing an implementation defect, record the failing test, root cause and
affected source. Preserve applied migration history and the original 2D evidence.
Only an explicitly allocated database with verified OID, owner and allocation
marker may undergo destructive migration tests. Never downgrade development.

AI evaluations must version cases, rubrics, prompt/model IDs, baselines, artifacts,
costs, latency, and failure analyses. Evaluate routing, tool selection, grounding,
budget adherence, itinerary usefulness, guardrails, unauthorized actions, and
human-review enforcement. Numeric thresholds require measurement and approval.

Use lifecycle labels `planned`, `in_progress`, `implemented`, `verified`, and
`production_ready` with supporting evidence. A folder or successful unit test
does not demonstrate production readiness.

For foundation checks, follow [local setup](docs/development/LOCAL_SETUP.md).
No dependency install, cloud command, or application runtime is needed.

## Security and responsibility

Never commit credentials, environment secrets, raw card data, or real traveller
data. Keep local secrets ignored; use placeholder-only examples and safe mocks.
Redact logs and traces before external observability is enabled. Obtain explicit
authorization before production infrastructure or financial operations.

The owner controls product/design approval, supplier/commercial accounts,
cloud/financial authorization, and merge/release. AI assistance supplies bounded
changes and concrete evidence; engineers remain accountable for understanding
and review. Record contributions and assistance accurately.

The repository is initially private. Publication timing, disclosure review, and
license remain OPEN-13. Public updates must draw from actual milestones and
verification and protect confidential supplier information and personal data.
