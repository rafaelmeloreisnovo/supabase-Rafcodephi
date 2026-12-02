# SPDX-License-Identifier: Apache-2.0
"""Offline route/source verifier; no SQL, network or write."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAT = ROOT / "rafcodephi/governance/evidence/reconstruction_routes.v1.json"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def main():
    doc = json.loads(CAT.read_text(encoding="utf-8"))
    head = doc["predecessor_commit"]
    require(bool(re.fullmatch(r"[0-9a-f]{40}", head)), "invalid predecessor")
    require(doc["claim_allowed"] is False, "claim promoted")
    paths = {}
    for item in doc["inventory"]:
        path = item["path"]
        require(path.startswith("rafcodephi/") and ".." not in Path(path).parts and path not in paths, "invalid/duplicate path")
        require(bool(re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha1"])), "invalid blob")
        paths[path] = item["git_blob_sha1"]
    actual = {}
    for line in git("ls-tree", "-r", "-z", head, "--", "rafcodephi").split(b"\0"):
        if line:
            meta, name = line.split(b"\t", 1)
            mode, kind, sha = meta.decode("ascii").split()
            require(kind == "blob" and mode in ("100644", "100755"), "unexpected predecessor entry")
            actual[name.decode("utf-8")] = sha
    require(actual == paths, "predecessor catalog mismatch")
    require(git("rev-parse", head + ":rafcodephi").decode().strip() == doc["predecessor_overlay_tree"], "tree mismatch")
    require(blob_id((ROOT / "LICENSE").read_bytes()) == doc["root_license_blob_sha1"], "root license mismatch")
    mutable = set(doc["mutable_pointers"])
    require(mutable == {"rafcodephi/README.md", "rafcodephi/AGENTS.md"}, "unexpected pointer exception")
    for path, sha in paths.items():
        p = ROOT / path
        require(p.is_file() and not any(q.is_symlink() for q in (p, *p.parents) if q != ROOT and ROOT in q.parents), "invalid checkout path: " + path)
        if path in mutable:
            require(p.read_bytes().startswith(git("show", head + ":" + path)), "non-additive pointer: " + path)
        else:
            require(blob_id(p.read_bytes()) == sha, "checkout blob mismatch: " + path)
    routes, seen = {}, []
    for r in doc["routes"]:
        rid = r["id"]
        require(bool(re.fullmatch(r"R[0-9]{2}", rid)) and rid not in routes, "invalid route")
        require(r["claim_allowed"] is False, "route claim promoted")
        require(all(p in paths for p in r["sql"] + r["docs"]), "missing route source")
        require(all(p.endswith(".sql") for p in r["sql"]), "non-SQL source")
        seen.extend(r["sql"])
        routes[rid] = r
    sql = {p for p in paths if p.endswith(".sql")}
    require(set(seen) == sql and len(seen) == len(sql), "SQL coverage mismatch")
    order = doc["dependency_order"]
    require(set(order) == set(routes) and len(order) == len(routes), "order mismatch")
    visited = set()
    for rid in order:
        require(set(routes[rid]["depends_on"]) <= visited, "unknown/cyclic/out-of-order dependency")
        visited.add(rid)
    for path in doc["entrypoints"]:
        require(path.startswith("rafcodephi/") and ".." not in Path(path).parts and (ROOT / path).is_file(), "missing/invalid entrypoint")
    print(f"PASS_SCOPED inventory={len(paths)} sql={len(sql)} routes={len(routes)}; SQL_RUNTIME=NOT_RUN")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e:
        print("FAIL: " + str(e), file=sys.stderr)
        sys.exit(1)
