# Milestone 3E — backend account foundation

Implemented locally on 2026-12-21; awaiting independent review, not production
approval. Authority: [accepted 3E specification](../../specs/features/MILESTONE_3E_ACCOUNTS_OWNERSHIP_SPEC_DRAFT.md)
and the subsequent account-only implementation authorization recorded in
[project continuity](CODEX_PROJECT_CONTINUITY.md). See the
[execution baseline](../engineering-log/MILESTONE_3E_ACCOUNT_FOUNDATION_BASELINE.md).

## Identity and HTTP boundary

FastAPI reuses the unchanged injected [RS256 verifier](API_IDENTITY_BOUNDARY.md).
Only its verified issuer/subject identifies an account; no browser identity,
email linking, implicit bootstrap, provider activation or runtime JWKS is added.
The default factory still has no configured key provider. Missing credentials
return sanitized 401/Bearer; a supplied token without a configured verifier fails
as a sanitized internal configuration error, never an authenticated fallback.

| Endpoint | Exact scope | Contract |
| --- | --- | --- |
| `POST /api/v1/accounts` | `account:bootstrap` | Required exact `{}` body, no query fields. Return 201 on committed creation or 200 on existing active account, `{id}` and `Location: /api/v1/me`. |
| `GET /api/v1/me` | `account:read` | No identity/query parameters; `{id}` for the current active account only. Missing account: 403 `account_required`; never creates a row. |

Disabled accounts and insufficient scope return existing 403 `permission_denied`.
Requests with invalid authorized input use the existing sanitized 422 envelope.
Malformed JSON may return 422 before authentication under the accepted
framework-native policy. SQL never runs in authentication/scope dependencies.
Existing request IDs, error redaction and database-failure contracts remain.
An issuer exceeding the approved 512-character account bound is incompatible
trusted configuration and fails closed internally; it is not trimmed or remapped.

The use case starts one transaction before account lookup. Repositories neither
begin nor commit it. `INSERT ... ON CONFLICT ON CONSTRAINT
uq_accounts_issuer_subject DO NOTHING RETURNING ...` identifies the creator;
after a conflict, a new READ COMMITTED statement reads the committed binding.
There is no uncertain-write retry, unique-error recovery on an aborted session,
reactivation or second commit owner. Response success follows commit; failures
roll back and the request dependency closes the session.

## Schema and runtime authority

Revision `20261221_0002`, parent `20261201_0001`, adds only `public.accounts`:

- Application-generated UUID primary key; no database-generated identity default.
- Required issuer `varchar(512)` and subject `varchar(255)`, both deterministic
  `C` collation; unique exact `(issuer, subject)`, with named nonempty/length checks.
- Subject must contain printable non-space ASCII, matching the accepted verifier.
- Required timezone-aware `created_at`, database `CURRENT_TIMESTAMP` default.
- Required `active`, database default true. No account administration endpoint.

The DDL owner is `tc_migration`. The API role has account SELECT and column-level
INSERT for `id`, `issuer`, `subject` only; it cannot supply active/created_at,
UPDATE, DELETE, TRUNCATE or administer the schema. Existing draft/revision grants
are unchanged. Readiness requires exactly the new head and exact draft/account
schema, constraints, collations, ownership and required/narrow runtime grants.
An old revision, missing SELECT, excess INSERT(active) or even column-level
UPDATE(active) fails readiness. Liveness is independent. No startup/readiness DDL.

Qualification closure (2026-12-22): account readiness also rejects foreign keys
and standalone indexes not present in the approved account-only schema. PostgreSQL
reflection includes the unique identity constraint's backing index; that exact
named duplicate is accepted, while additional unique or nonunique indexes are
not. This is a read-only drift check, not authority to remove unexpected DDL from
an existing database. Exact issuer/subject readback is tested independently for
case-distinct subjects and distinct trusted-issuer configurations.

No ownership table is created. Existing draft schema, label/payloads and anonymous
trip POST/detail access remain unchanged in this account-only slice. Existing
databases intentionally fail the new readiness contract unless separately approved
for upgrade; do not migrate them just to make readiness green. This is not a
customer release or permission to expose anonymous synthetic routes publicly.

## Migration and disposable allocation safety

The [allocator](../../automation/scripts/allocate_test_database.py) accepts the
explicit purpose `milestone-3e-accounts`. A new intent and allocation record bind
database name, OID, migration owner, marker, cluster identifier and loopback target.
Private environment files stay ignored with restricted ACLs. Old allocation
records retain their original default purpose/marker and are not rewritten.

The [migration runner](../../database/migration.py) refuses the account head/check
on historical-purpose allocations. New-purpose operations verify the actual
cluster identifier on the same migration connection, plus OID/owner/marker.
Downgrade is rejected before opening an account-allocation engine; the new
revision also refuses downgrade itself. No downgrade/deletion/reset is performed.
The explicit `--revision 20261201_0001` upgrade exists only to seed a freshly
allocated legacy-upgrade test, not to rewrite or reuse historical databases.

The historical Milestone 2 live harness is not the current account suite: its
head/schema assumptions remain historical. Use the new purpose-bound runner;
historical round-trip evidence and all retained targets remain unchanged.

## Authorized verification commands

Use the existing pinned uv 0.13.8 and Python 3.11.9. Do not modify protected
environments or resolve new dependency versions. The executed commands and
absolute external test directory are recorded in the baseline and retained JSON.

```powershell
# Existing uv executable; all dependency provisioning used the locked local cache.
$uvExecutable = '.\tmp\milestone-2b\tools\Scripts\uv.exe'
& $uvExecutable lock --check --offline

# Each invocation requires absent disposable AND retained output directories.
& .\tmp\milestone-3e-accounts\editable-check\Scripts\python.exe -B automation/validation/run_account_tests.py --directory tmp/milestone-3e-accounts/NEW_RUN --evidence-directory docs/engineering-log/evidence/milestone-3e-account-foundation-20261221/NEW_RUN
```

Do not run this historical command automatically on document read. First check
current authorization, tool/service readiness, exact cluster identity and evidence
destinations. This local runner intentionally pins the preserved cluster; changed
identities require investigation, not replacement of old records. It allocates
three NEW databases, never deletes them and does not skip unavailable live tests.

Ordinary tests join an external transaction with `create_savepoint`; the committed
persistence/recreated-app and concurrent tests use independent real sessions and
connections, not rollback-only substitutes. Test data in fresh allocations is
retained for review; successful committed proof rows are intentional, not a claim
that every target is empty. All final connections must be closed.

## Deferred work and preservation

No ownership, trip listing, customer UI integration, browser token custody,
Keycloak, delegation, booking or payment work is implemented here. The current
BFF remains identity-only and discards provider tokens; no business forwarding.
Frontend generated declarations are not extended for account UI integration yet.
Real provider/browser acceptance remains 3F; combined milestone acceptance is 3G.

Apply the [evidence policy](EVIDENCE_PRESERVATION.md). The new repository
[primary collection](../engineering-log/evidence/milestone-3e-account-foundation-20261221/)
retains sanitized records separately from disposable/private work. Its independent
off-device backup is pending separate authorization. This limitation does not
reconstruct the previously lost 78 historical records or close any OPEN identifier.
