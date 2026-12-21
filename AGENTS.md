# Coding agent instructions

Source: [Foundation Specification v1.0](docs/product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
especially sections 0, 3, 6, 8, and 10-16, plus the owner's authorized task.
Read the **entire specification before substantial changes**, then relevant ADRs,
feature specifications, code, and local evidence. This file applies repository-wide.

## Authority and scope

- Read [project continuity](docs/development/CODEX_PROJECT_CONTINUITY.md) for the
  current checkpoint, recovered sources, decision status and Git workflow. Maintain
  the relevant continuity, decisions, verification and limitations after future
  authorized checkpoints; do not rely on past ChatGPT conversations. Historical
  task restrictions below do not override later explicit owner authorization.
  Consequential Git approvals are operation-specific; the owner personally creates
  and merges GitHub PRs. Continuity records and proposals never authorize work.
- Later explicit owner decisions take precedence over the foundation; report
  conflicts rather than silently choosing requirements. Preserve `OPEN` items.
- The owner approved the initial product and engineering foundation on 2026-11-10;
  see the [approval record](docs/decisions/2026-11-10-foundation-approval.md).
  The owner also approved ADR-0002 and the revised Milestone 2 specification on
  2026-11-10. OPEN-14's Python API/database portion is decided for Milestone 2;
  worker and other packaging concerns keep OPEN-14 open. Milestone 2 is merged
  through PR #2 at `395b1d972813ea949c5dd4fd4f6a1d61577b4919`. On 2026-12-05
  the owner approved the bounded 3B design and authorized **3C static frontend
  foundation only**, including bounded installs, offline checks and documentation.
  See [ADR-0003](docs/decisions/ADR-0003-frontend-and-local-identity-conventions.md)
  and the [3C baseline](docs/engineering-log/MILESTONE_3C_BASELINE.md).
  Local Keycloak direction and short encrypted sessions are design decisions,
  not implemented authentication or authorization to provision identity services.
  All 17 OPEN identifiers remain; production identity and delegation stay open.
  Work on `feat/milestone-3-frontend-identity`; no staging/commit/push/PR.
  Do not run database/Docker operations or implement 3D-3G. Preserve the owner's
  environment, Python lock, historical 2B-2F reports and all database evidence.
  Historical 2E scope restrictions are retained in its unchanged report; this
  later owner task supersedes their use as current authorization.
  For a later separately authorized database task, downgrades
  require a recorded disposable allocation with verified identity/ownership;
  never downgrade development or infer deletion authority from a name prefix.
  See the historical [2E baseline](docs/engineering-log/MILESTONE_2E_BASELINE.md).
  Supplier integrations, production
  security/sizing and financial operations remain separately gated.
- Work within the current authorized task, branch, and acceptance criteria. Avoid
  unrelated modules, refactors, new application layers, and architectural redesign.
- Do not invent product requirements, integrations, benchmarks, tests, metrics,
  provider access, or operational readiness. Report failures and unresolved questions.
- No commit, push, branch change, PR, account registration, provisioning,
  credential activation, booking, or payment without explicit instruction.
- Require explicit owner authorization before production infrastructure or any
  financial operation, including purchases, capture, settlement, refunds, or
  cost-incurring cloud changes. Do not infer it from the product vision.

## Environment readiness and genuine manual intervention

- Before each implementation checkpoint, independently inspect its required tools,
  versions, services, configuration, permissions and external dependencies. Include
  Docker Desktop, PostgreSQL, credentials, identity providers and cloud resources
  only as applicable to the authorized scope. Check configuration availability
  without exposing secrets; do not assume a prerequisite is missing or healthy.
- Perform operations yourself when capable and currently authorized. Do not ask
  the owner to perform routine work that Codex can safely complete within scope.
- When owner intervention is genuinely necessary, proactively provide all five:
  **Action required** (exact owner action), **Reason** (checkpoint dependency),
  **Instructions** (clear Windows steps), **Verification** (how Codex will confirm
  completion), and **Impact** (what other authorized work can continue).
- Never request secrets in chat or bypass a missing prerequisite. Do not install
  software, modify protected databases, provision infrastructure, incur charges or
  perform other consequential operations beyond the current authorization.
- After the owner satisfies a prerequisite, verify it independently and resume
  authorized work without asking for the same configuration or permission again.
  Completed prerequisites do not grant authority for a different operation.
- Maintain actual readiness, blockers, satisfied prerequisites and current scope
  in [project continuity](docs/development/CODEX_PROJECT_CONTINUITY.md) and the
  relevant checkpoint records, without recording credential values. Historical
  tool/service evidence is not proof of current health. This permanent rule does
  not itself authorize implementation, service activation or Git publication.

## Architectural boundaries

- Preserve all section 8 directories and component names, including the
  foundation additions. A placeholder never proves a component is implemented.
- Keep the API, agent worker, and background worker as the three intended backend
  roles; frontends deploy separately. Logical agents need not be separate LLMs,
  processes, or microservices.
- Agents recommend and prepare. Tools expose bounded capabilities. Integrations
  isolate suppliers. Domain services enforce business and money rules. Security
  services enforce authenticated authority, ownership, and delegated scope.
- PostgreSQL owns business state; LangGraph checkpoints own workflow continuity.
  Keep booking/payment state independent, durable, auditable, and replay safe.
- Privileged supplier writes require deterministic validation, current specific
  approval, idempotency, and reconciliation. Unknown outcomes require investigation
  before retry. Payment success alone does not confirm a booking or issued ticket.
- Treat user/model/retrieved/MCP/provider content as untrusted. Use least privilege,
  typed contracts, redaction, and bounded tool access. MCP is not required for
  every internal tool. Do not select optional infrastructure without evidence/ADR.

## Secrets and data

- Never commit secrets, private keys, raw payment data, real passenger documents,
  or sensitive customer fixtures. Never put secrets in AI prompts or logs.
- Use ignored local environment variables/files; keep
  [.env.example](.env.example) placeholder-only. An environment file is optional.
- Review [.gitignore](.gitignore), changed files, and Git-visible credential
  patterns. A clean pattern scan is limited evidence, not a security guarantee.
- Use deterministic mocks and approved sandbox data before external integration.
  No live booking, payment, or refund until separately authorized and verified.

## Verification and documentation

- Future Codex audit and verification tasks must follow the
  [evidence-preservation policy](docs/development/EVIDENCE_PRESERVATION.md):
  plan retained locations before consequential verification, keep historical and
  newly reproduced evidence distinct, verify manifests/copies, and report any
  pending independent backup before claiming preservation complete.
- Provide appropriate tests for implemented behavior, including meaningful failure
  cases. For foundation-only edits use static checks; do not create fake product
  tests or workflows claiming unimplemented suites passed.
- Run the local [foundation validator](automation/validation/Test-RepositoryFoundation.ps1),
  `git diff --check`, and `git status --short --untracked-files=all` for this task.
  Report exact commands, exit results, actual test counts when available, and
  anything unrun or unverified. Inspect new files as well as tracked diffs.
- Update relevant requirements, decisions, engineering evidence, and limitations
  for meaningful changes. Date ADRs and record context, alternatives, trade-offs,
  and actual approval state. Do not manufacture approval or research.
- Keep `planned`, `in_progress`, `implemented`, `verified`, and `production_ready`
  distinct. Record the evidence and limits behind each status.
- Describe human decisions and AI assistance accurately. Stop after the authorized
  task and verification; provide a complete file inventory for owner review.
