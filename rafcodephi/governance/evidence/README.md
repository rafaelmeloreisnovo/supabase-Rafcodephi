<!-- SPDX-License-Identifier: Apache-2.0 -->
# RAFCODEΦ — SQL evidence contract V1

![Source](https://img.shields.io/badge/source-review_candidate-blue)
![SQL%20runtime](https://img.shields.io/badge/SQL_runtime-NOT_RUN-lightgrey)
![Deployment](https://img.shields.io/badge/deployment-NOT_RUN-lightgrey)
![License%20boundary](https://img.shields.io/badge/legacy-Apache--2.0-blue)
![Certification](https://img.shields.io/badge/certification-NOT_CLAIMED-lightgrey)

Badges describe this review candidate, not the state of all Supabase or a CI attestation.
Never label a build, database or certification PASS without exact evidence.

## Chain
Intent -> requirement ID -> source comment -> implementation -> test -> exact blob -> receipt -> successor.
The [contract](sql_contract.v1.json) pins 18 SQL predecessor files and the root LICENSE.
Run `python3 rafcodephi/governance/evidence/verify_sql_contract.py` from a checkout with a trusted commit.
Git blob SHA-1 is Git object identity, not raw SHA-256 or proof of authorship.
Whitespace/comment edits invalidate the source identity but do not imply runtime or performance changes.
Do not auto-regenerate the baseline after failure; record reviewed supersession.

## Controlled change
RSC-001..003: [review SQL](../sql/rafdb_truncate_guard_v1.REVIEW.sql), [synthetic test](../sql/rafdb_truncate_guard_v1.test.sql).
Existing function is reused; no historical SQL, upstream code, RLS or grants rewritten.
Run SQL only on a disposable PostgreSQL database; the review script rolls back and is not a migration.
Do not replay a production migration or test TRUNCATE on a data-bearing ledger.
The test fixture does not prove provider enforcement; deployment requires explicit authorization,
backup/restore, privileges, exact migration and independent negative test evidence.

## Attribution and rights
Preserve root LICENSE, existing NOTICE and per-file notices. Changes are identified here and in source.
The existing governance overlay is Apache-2.0; no retroactive commercial restriction is imposed.
The separately prepared BitContract research core and its proposed noncommercial license are NOT included.
Before distributing that core, verify contributor rights and approved license/contract, including audit terms.
No automatic assertion of sole copyright ownership; no automatic fines, telemetry or third-party access.

## Standards alignment, not certification
ISO/IEC 27001:2022: controlled change, evidence and risk assessment.
ISO/IEC 25010:2023: integrity, maintainability and testable quality.
NIST SSDF: source protection, provenance and verification.
SPDX: license identifiers; Apache-2.0 section 4: preserve applicable attribution and notices.
References: https://www.iso.org/standard/27001 ; https://www.iso.org/standard/78176.html ;
https://csrc.nist.gov/pubs/sp/800/218/final ; https://www.apache.org/licenses/LICENSE-2.0.html .
No formal certification, independent audit, benchmark, or full CI is asserted.

## Rollback / evidence
Baseline fd9fcb1b71cdfb403e2fdec4eca13dbb47c7685e. Existing files pinned, no provider changes.
SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM.
claim_allowed=false. Rollback: abandon branch or revert additive commit after review.

## Migration inventory reconciliation

`reconcile_migrations.py` accepts a local authorized migration inventory and a separately reviewed filename mapping. It is read-only, uses the Python standard library, and does not connect to a database. Name matches are candidates only; unmatched records remain `TOKEN_VAZIO_SOURCE_REF`. SQL equivalence is not tested. Never publish private input/output inventories. Run `python3 reconcile_migrations.py inventory.json rules.json` and `python3 -m unittest -v test_reconcile_migrations` from this directory.
