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
                expected = item["git_blob_sha1"]
                baseline_blob = git(
                    "rev-parse", f'{self.predecessor}:{item["path"]}'
                )
                head_blob = git(
                    "rev-parse", f'{self.audit_head}:{item["path"]}'
                )
                worktree_blob = git("hash-object", "--", item["path"])
                self.assertEqual(baseline_blob, expected)
                self.assertEqual(head_blob, expected)
                self.assertEqual(worktree_blob, expected)

    def test_inventory_paths_are_unique_and_counted(self) -> None:
        paths = [item["path"] for item in self.manifest["files"]]
        self.assertEqual(len(paths), 38)
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(self.receipt["file_inventory_count"], len(paths))

    def test_only_the_five_declared_audit_files_were_added(self) -> None:
        changed = git(
            "diff", "--name-status", "--no-renames",
            f'{self.predecessor}..{self.audit_head}'
        ).splitlines()
        actual = sorted(tuple(line.split("\t", 1)) for line in changed)
        paths = self.manifest["audit_change_paths"]
        self.assertEqual(len(paths), 5)
        self.assertEqual(len(paths), len(set(paths)))
        expected = sorted(("A", path) for path in paths)
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
