# Business API boundary

FastAPI owns business validation, persistence and future authorization. This
frontend has no HTTP client, forwarding handler, database connection, credentials
or runtime API calls. Static presentation stays in `src/app`, `src/components`
and `src/features`; future typed API access belongs here after separate review.

[`contracts.d.ts`](contracts.d.ts) describes only the existing Milestone 2 OpenAPI
contract, generated offline with the [documented export process](../../../../../docs/development/FRONTEND_SETUP.md).
It does not add endpoints
or promise authentication, ownership, listing or any Milestone 3 behavior.
