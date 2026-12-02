# SPDX-License-Identifier: Apache-2.0
"""RSC-003: verify exact legacy bytes plus literal requirement bindings.
Run from repository root. No database connection, network, or writes.
The manifest/validator must themselves be pinned by an independently trusted commit.
"""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "rafcodephi/governance/evidence/sql_contract.v1.json"

def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def verify():
    cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert cfg["claim_allowed"] is False
    assert blob_id((ROOT / "LICENSE").read_bytes()) == cfg["root_license_blob_sha1"]
    paths = set()
    for entry in cfg["baseline_sql"]:
        p = ROOT / entry["path"]
        assert p.is_file() and not p.is_symlink(), entry["path"]
        assert entry["path"] not in paths
        paths.add(entry["path"])
        assert blob_id(p.read_bytes()) == entry["git_blob_sha1"], entry["path"]
    assert len(paths) == 18
    for req in cfg["requirements"]:
        assert re.fullmatch(r"RSC-[0-9]{3}", req["id"])
        for key in ("source", "test"):
            p = ROOT / req[key]
            assert p.is_file() and not p.is_symlink(), req[key]
            assert req["id"] in p.read_text(encoding="utf-8"), req[key]
    print("PASS_SCOPED: 18 baseline SQL blobs, root license, literal requirement links; SQL NOT_RUN")

if __name__ == "__main__":
    if not __debug__:
        sys.exit("Refuse optimized Python: assertions required")
    verify()
