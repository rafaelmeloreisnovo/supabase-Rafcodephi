<!-- SPDX-License-Identifier: Apache-2.0 -->
# Scoped license review — provenance/non-regression audit

**Review date:** 2027-01-02  
**Repository:** `rafaelmeloreisnovo/supabase-Rafcodephi`  
**Predecessor:** `76098308eb85bf3f6f1b35ddaf4fa4262de99125`  
**Scope:** five additive governance/evidence files in the draft PR; existing upstream and overlay files are inventoried but not modified.

## Findings

1. The repository API reports Apache-2.0. The existing `rafcodephi/LICENSE.md` states that the root `LICENSE` remains the complete upstream Apache-2.0 license and that the overlay document does not replace, narrow, or relicense upstream Supabase components.
2. The existing `rafcodephi/PROVENANCE.json` records the root license blob as `49ea124025275674563eeff03af0f653ca49fdc0`, matching its stated upstream baseline.
3. The proposed files are an additive JSON provenance inventory, a JSON receipt, a Python standard-library test, this review note, and a GitHub Actions workflow. They contain no copied Supabase source, vendored dependency, secret, production database credential, or private provider content.
4. New files declare or preserve the repository's Apache-2.0 licensing intent. No existing copyright notice, root license, upstream file, or contributor attribution is changed.
5. The manifest distinguishes GitHub blob SHA-1 identity from SHA-256 of the serialized manifest. It does not assert that ownership of the fork proves authorship of upstream content or every existing overlay artifact.

## Scoped decision

**Result:** `NO_BLOCKER_IDENTIFIED_WITHIN_THIS_ADDITIVE_CHANGE`.

**Not a legal opinion or final legal clearance.** This review does not independently establish every historical contributor's authority, resolve per-file/embedded third-party exceptions across the Supabase monorepo, or grant patent/trademark rights. The root Apache-2.0 license remains authoritative. Any exception requires path-specific human review before redistribution or relicensing.

**Merge gate:** keep the PR in draft until branch protection is actually configured, automated checks pass on the exact PR head, and a human reviewer explicitly approves the license and merge.
