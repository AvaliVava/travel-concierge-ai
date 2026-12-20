# Engineering evidence preservation

Recorded 2026-12-20. Mandatory for future Codex audits and consequential
verification under the owner's Handoff v2.0, Section 48 requirements, supplied
explicitly in the evidence-preservation task. This is an evidence-handling policy,
not authorization to run tests, access services, publish, or advance a milestone.

Authority: [Foundation Specification v1.0](../product-requirements/TRAVEL_CONCIERGE_PROJECT_FOUNDATION_SPEC_v1.0.md),
[agent instructions](../../AGENTS.md), and the later explicit owner task.
Checkpoint context: [3D.2c route-integration record](../engineering-log/MILESTONE_3D2C_ROUTE_INTEGRATION_BASELINE.md).

## Plan retained storage before verification

- Identify the authoritative retained destination and authorized scope before
  consequential verification. Temporary directories must never be the sole
  retained location for important evidence. Keep disposable workspaces separate.
- Use checkpoint-specific, uniquely named collections outside temporary trees.
  Verify normal local paths and reject reparse links, destination collisions and
  existing data. Never silently replace an earlier collection or historical file.
- Keep large or private audit collections out of public Git. Commit suitable
  engineering summaries and policy only after the separate publication approval.
  Ignored files and a Git remote are not, by themselves, verified evidence backups.

## Preserve provenance without reconstructing history

Maintain distinct categories:

- **A: authentic surviving historical evidence.** Original accessible records
  whose identities can be checked against recorded anchors. Identify whether a
  record came from implementation, qualification closure, or independent review.
- **B: current independent verification.** New independent results for a stated
  source snapshot. Never describe these as recovered historical execution records.
- **C: missing historical evidence.** Authentic missing-file inventories,
  reconciliation reports and owner dispositions only. Do not generate substitute
  files purporting to be lost originals. Keep unrecoverable provenance explicit.

Preserve essential source manifests, reports, test outputs (including relevant
failures), mutation summaries and decisions through an explicit file allowlist.
Exclude dependency installations, caches, build workspaces and unrelated data.
New preservation-administration records must be labelled with their actual
creation time and purpose, not presented as historical audit output.

## Privacy gate

Screen selected files without printing sensitive matches. Exclude credentials,
private keys, tokens, authorization codes and sensitive provider responses,
including concrete synthetic values where the authorized retention rules exclude
them. Retain safe outcome summaries when raw negative-control output is unsafe.
Hash manifests may identify a sensitive source path without retaining its content.

If substantive evidence cannot safely be copied, stop that part, leave the
original untouched and record the omission without secret values. Do not silently
redact an original. A redacted derivative requires authorization, separate identity
and explicit provenance. Pattern screening is limited evidence, not a guarantee
that all confidential information has been detected.

## Identity and local verification

For every selected file record:

- Original source path and retained relative path.
- Evidence category, producer/provenance and relevant source revision.
- File size and SHA-256 digest; prior identity anchor where one exists.
- Preservation time and any omission, sensitivity or verification limitation.

Check existing recorded identities before copying. A preservation-time digest is
not an original execution-time digest. Copy without changing originals, then
independently reopen and hash every retained file. Stop on a mismatch. Retain the
explicit allowlist, omissions, verification result and a complete checksum index.
Hash the manifest/checksum index separately; do not claim self-referential hashes
authenticate themselves. SHA-256 establishes byte identity against an anchor,
not the truth, authorship or completeness of a test execution.

## Independent backup and restoration

- Maintain a separately protected independent backup at an owner-authorized
  destination. A second folder on the same drive is not an off-device backup.
- Do not select cloud accounts, upload data or use an external drive without
  explicit authorization. Record the actual location and protection limitations.
- Read back and verify all backup hashes. Never call a copy verified merely
  because the transfer command succeeded.
- Test restoration into a fresh, authorized disposable destination where
  appropriate, compare all restored identities, and never overwrite originals.
  A local restoration check tests recoverability of those bytes; it is not an
  independent backup, hardware-failure test or disaster-recovery guarantee.

## Retention and acceptance gates

Retain essential accepted checkpoint evidence, manifests and missing-evidence
dispositions until the owner authorizes a retention schedule or deletion. No
automatic cleanup of retained collections. Record actual destinations, access
limitations, owner retention decisions and restore results. Do not claim strong
immutability from a read-only attribute or local folder alone.

Before unqualified evidence-preservation acceptance require:

1. Source identity and authorized scope established.
2. Privacy-screened allowlist and truthful A/B/C provenance.
3. Verified primary copies, manifests and explicit omissions.
4. Verified separate independent backup and applicable restoration evidence.
5. Owner disposition of missing historical provenance and other qualifications.
6. Unchanged protected source/evidence and a separately authorized Git decision.

Report safe partial completion when a gate is pending. Passing current tests does
not erase historical evidence loss. This policy does not confer production
readiness or close architecture, identity-provider or OPEN-register decisions.

## Current 3D.2c retention boundary

The owner authorized collection `2026-12-20-001` at
`C:/Users/VaVa/Documents/TravelConciergeEvidence/3d2c-route-integration/2026-12-20-001/`.
The owner approved qualified disposition of the loss of 7,339 historical files,
including 78 substantive records; their execution provenance remains incomplete
and timing/cause unestablished. No reconstruction is authorized.

No off-device backup destination is authorized. Local copy/readback or local
restoration success must therefore be reported separately from the **pending
independent backup gate**. See the checkpoint record for actual operations and
results; the destination authorization alone is not evidence of successful copying.
