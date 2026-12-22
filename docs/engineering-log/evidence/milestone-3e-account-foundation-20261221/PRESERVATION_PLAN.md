# Account-foundation evidence plan — 2026-12-21

Authorized checkpoint: backend accounts only, from merged PR #9 at
`db62f333a393c3832c1161cf5cf3ce21e08da6e5`.

This newly allocated repository collection retains small sanitized preflight,
source-preservation, test-result and allocation summaries. It is the primary
retained record, not a disposable test workspace. No earlier collection is reused.
Ignored `tmp/milestone-3e-accounts/` contains only disposable build/test work and
private allocation environment files; important results must be retained here.
Do not copy environment files, credentials, signing keys, bearer tokens or rows.
Record execution commands, outcomes and identities without those values.

Generate SHA-256 identities and read back retained records before handoff. These
are current checkpoint records, not recovered historical execution evidence.
An independent off-device backup destination is not authorized for this new
collection: the backup gate remains pending; do not claim preservation complete.
The owner must separately authorize backup and any backend Git publication.

The collection-local `.gitattributes` disables Git text/EOL conversion for retained
records and administration files. Hashes identify their actual original retained
bytes, including captured Windows line endings; do not normalize an old record to
make a checksum match. This setting applies only to this new evidence collection.

Do not delete any retained database, historical evidence or protected environment.
