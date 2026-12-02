<!-- SPDX-License-Identifier: Apache-2.0 -->
# Reconstruction and contribution runbook V1

## 0. Entry and authority
[START HERE](../../START_HERE.md) → [catalog](reconstruction_routes.v1.json) → chosen route → source → test → receipt. Upstream and scoped AGENTS govern code. Each producer owns its source; provider owns migration history, ACL and runtime evidence. Use the authorized private router/current state when applicable, without copying private documents into this repo. SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM. DRAFT/REVIEW are source states; MERGED is Git history; NOT_RUN is not FAIL; PASS_SCOPED is limited to measured scope. Re-observe current HEAD and exact check results.

## 1. Reproduce Git source
From an authorized checkout:
```sh
git fetch origin
git ls-tree -r 42ce8fde84027c9dd1199de2b19759aaa9f36429 -- rafcodephi
git diff --name-status 42ce8fde84027c9dd1199de2b19759aaa9f36429 HEAD -- rafcodephi
python3 rafcodephi/governance/evidence/verify_reconstruction_routes.py
python3 rafcodephi/governance/evidence/verify_sql_contract.py
(cd rafcodephi/governance/evidence && python3 -m unittest -v test_reconcile_migrations)
```
The route verifier checks all predecessor paths/blob identities, current preserved files, additive pointers, SQL coverage and dependency order. Git blob SHA-1 is object identity, not raw SHA-256 or proof of title. If shallow history lacks predecessor, retrieve the pinned ref through authorized Git. Do not silently regenerate a failed baseline. If bytes differ due to checkout attributes, inspect Git object and conversion; do not rewrite originals solely to pass a hash.

## 2. Route and test
Choose an R identifier, inspect its dependencies/external prerequisites and existing docs. If a dependency or rights gate is missing, record TOKEN_VAZIO_DEPENDENCY and stop that route only. Navigation order is not a migration order.
- Offline: run the validators and crosswalk unit tests; use private authorized inventory locally. Name matches are candidates, not DDL equivalence. Never commit private inventories or results.
- SQL: use disposable PostgreSQL with expected roles, reviewed exact source and approved synthetic fixtures. Some drafts contain COMMIT; they are not rollback-only. Verify isolated target and use psql with ON_ERROR_STOP=1. Never execute the entire directory. R13 needs legacy rejector installed; run temporary fixture test, not live ledger. R11's current test assumes a populated link; build a disposable fixture. R12 VERIFY is read-only; ensure authorized source views.
- Provider: read-only catalog inspection of definition, grants, RLS/FORCE, triggers, dependencies and exact migration lineage. No provider changes, new permissions or deployment without separate approval, backup/restore and negative access checks. Provider evidence remains private.

## 3. Pull requests
[PR #16](https://github.com/rafaelmeloreisnovo/supabase-Rafcodephi/pull/16) is the two-parent upstream reconciliation candidate, pinned upstream 2135b29416831c0c9bec554c86dd2d806577a085 and merge candidate 6a71f30402c187e777dfad622ad71d8a1eb6f119. [PR #15](https://github.com/rafaelmeloreisnovo/supabase-Rafcodephi/pull/15) is the separate SQL/evidence route. At observation both were draft and mergeable; that is not authorization or CI success. Recheck actual heads, rules, reviews and exact checks. Suggested sequence: validate #16, then reconcile #15 on the new base and rerun gates; preserve history. Check dependency PRs #13/#14 against reconciled dependency versions; do not duplicate or downgrade. For contribution upstream, branch from fresh exact official base, isolate one generic fix and tests, preserve license/attributions, obtain approval before submitting to official repository. Do not submit private overlay or restricted research material.

## 4. Failure and recovery
Record route, predecessor, source/blob, requirement, command/environment, exit status, evidence ref/hash, gap, authority, rollback and next. Append successor receipts; do not erase failures. On source mismatch stop and compare pinned predecessor/successor. On CI failure retrieve exact-head logs, isolate smallest reversible fix and rerun. If merge blocked leave review; if approved deployment fails use provider-tested rollback and record correction. No automatic destructive rollback. Draft/HOLD is not merge enforcement. Use [federated receipt schema](../../FEDERATED_RECEIPT_V1.schema.json) when applicable, without copying sensitive payloads.

## 5. Expectations and rights
P01–P04 are proposals or partial/blocked; no research code with restrictive license is included. Preserve Apache-2.0 legacy and notices; new noncommercial license and commercial audit/penalty terms require rights and legal approval. [Evidence controls](README.md) and [security acceptance](../SECURITY_ACCEPTANCE_V1.md) map methods to standards, not certification. No performance claim without comparable measurements. Catalog/receipt establish source identity only; SQL runtime and private migration equivalence not tested in this cycle.

## 6. Reproduce the new route verifier tests

```sh
(cd rafcodephi/governance/evidence && python3 -m unittest -v test_verify_reconstruction_routes)
```

The [test source](test_verify_reconstruction_routes.py), [synthetic test log](route_test.synthetic.log.txt) and [successor receipt](receipt.route_test.v1.json) record 12/12 local tests at the exact verifier/test blobs (one positive, eleven negative). This is PASS_SCOPED for synthetic Git fixtures, not a full repository checkout, SQL runtime or CI approval. The full checkout was blocked by DNS in that execution environment. The earlier [catalog receipt](receipt.reconstruction_routes.v1.json) remains historical. Re-run on the current trusted checkout before promotion; record a new receipt rather than overwriting either one.
