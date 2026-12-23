#!/usr/bin/env python3
"""Fetch the pinned documents of Study 3 into the packs.

  python3 fetch_documents_s3.py [--packs ../athena-sim/packs]

The texts of the standards are not in this repository. For every document of packs/<standard>-s3/documents.json this
script finds the pin with the same SHA-256 in standards.json (documents of Studies 1 and 2) or in
../athena-corpus/pins/study3_pins.json, reads the file at the pinned commit (blobless shallow fetch), checks the SHA-256
and writes it to packs/<standard>-s3/documents/. A document that is there already is checked and kept. Needs git and
network access."""
import argparse, glob, hashlib, json, os, sys, tempfile
from fetch_standards import run

HERE = os.path.dirname(os.path.abspath(__file__))


def pins():
    out = {}
    with open(os.path.join(HERE, "standards.json"), encoding="utf-8") as f:
        docs = [(d["doc_repo"], d) for d in json.load(f)["standards"]]
    with open(os.path.join(HERE, "..", "athena-corpus", "pins", "study3_pins.json"), encoding="utf-8") as f:
        docs += [(d["repo"], d) for d in json.load(f)["documents"]]
    for repo, d in docs:
        out[d["sha256"][os.path.basename(d["doc_path"])]] = (repo, d["commit"], d["doc_path"])
    return out


def fetch(repo, commit, path):
    with tempfile.TemporaryDirectory(prefix="athena2_fetch_") as tmp:
        run(["git", "init", "-q", tmp])
        run(["git", "remote", "add", "origin", repo], cwd=tmp)
        run(["git", "fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", commit], cwd=tmp)
        return run(["git", "show", "%s:%s" % (commit, path)], cwd=tmp, binary=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--packs", default=os.path.join(HERE, "..", "athena-sim", "packs"))
    a = ap.parse_args()
    known = pins()
    for index in sorted(glob.glob(os.path.join(a.packs, "*-s3", "documents.json"))):
        with open(index, encoding="utf-8") as f:
            docs = json.load(f)["documents"]
        for d in docs:
            path = os.path.join(os.path.dirname(index), d["path"])
            if os.path.exists(path):
                with open(path, "rb") as f:
                    data = f.read()
                state = "present"
            else:
                data = fetch(*known[d["sha256"]]).replace(b"\r\n", b"\n")
                state = "fetched"
            if hashlib.sha256(data).hexdigest() != d["sha256"]:
                sys.exit("STOP: %s does not have the pinned SHA-256" % d["id"])
            if state == "fetched":
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(data)
            print("%-8s %s" % (state, d["id"]))


if __name__ == "__main__":
    main()
