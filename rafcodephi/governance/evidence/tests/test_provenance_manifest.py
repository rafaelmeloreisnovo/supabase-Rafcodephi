# SPDX-License-Identifier: Apache-2.0
"""Non-regression checks for the frozen RAFCODE-Φ provenance inventory.

These tests verify source identity and scope only; they do not claim runtime
correctness, SQL deployment parity, or end-to-end provider behavior.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MANIFEST_PATH = ROOT / "rafcodephi/governance/evidence/PROVENANCE_MANIFEST_V1.json"
RECEIPT_PATH = ROOT / "rafcodephi/governance/evidence/PROVENANCE_RECEIPT_V1.json"


def git(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, text=True, stderr=subprocess.STDOUT
    ).strip()


class ProvenanceManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest_bytes = MANIFEST_PATH.read_bytes()
        cls.manifest = json.loads(cls.manifest_bytes)
        cls.receipt = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
        cls.predecessor = cls.manifest["baseline"]["predecessor_commit"]
        cls.audit_head = os.environ.get("AUDIT_HEAD_SHA", "HEAD")

    def test_receipt_hash_matches_exact_manifest_bytes(self) -> None:
        actual = hashlib.sha256(self.manifest_bytes).hexdigest()
        self.assertEqual(actual, self.receipt["manifest_sha256"])

    def test_receipt_and_manifest_share_predecessor(self) -> None:
        self.assertEqual(self.predecessor, self.receipt["predecessor_commit"])
        self.assertEqual(self.receipt["repository"], self.manifest["repository"]["full_name"])
        self.assertEqual(self.receipt["claim_allowed"], False)

    def test_predecessor_is_ancestor_of_audited_head(self) -> None:
        git("cat-file", "-e", f"{self.predecessor}^{{commit}}")
        git("cat-file", "-e", f"{self.audit_head}^{{commit}}")
        subprocess.run(
            ["git", "merge-base", "--is-ancestor", self.predecessor, self.audit_head],
            cwd=ROOT,
            check=True,
        )

    def test_every_inventoried_blob_matches_the_frozen_git_object(self) -> None:
        for item in self.manifest["files"]:
            with self.subTest(path=item["path"]):
                actual = git("hash-object", "--", item["path"])
                self.assertEqual(actual, item["git_blob_sha1"])

    def test_only_the_five_declared_audit_files_were_added(self) -> None:
        changed = git(
            "diff", "--name-only",
            f'{self.predecessor}..{self.audit_head}'
        ).splitlines()
        expected = sorted(self.manifest["audit_change_paths"])
        self.assertEqual(sorted(changed), expected)


if __name__ == "__main__":
    unittest.main()
