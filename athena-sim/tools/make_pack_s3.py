#!/usr/bin/env python3
"""Assemble packs/<standard>-s3/ for one standard of Study 3 from its parts.

  python tools/make_pack_s3.py --standard mozilla --ontology s3_ontology/mozilla/mozilla_ontology.json \
      --core s3_ontology/mozilla/core_rules.json [--exemptions s3_ontology/mozilla/core_exemptions.json] \
      --doc ID PATH FORMAT TITLE ... [--section-map section_map.json] [--out athena-sim/packs]

Copies the ontology (as <standard>_ontology.json or the name athena_s3.packs.ONTOLOGY_FILES gives), the core table and the
exemptions into packs/<standard>-s3/, copies every document into packs/<standard>-s3/documents/ with line endings normalised to
LF, and writes documents.json with the SHA-256 of each copy (athena_s3.packs checks it on every load). The section table is
copied if given. Nothing in standards/ or in the packs of Studies 1 and 2 is touched. The command refuses to overwrite a pack
whose files differ unless --force is given.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from athena_s3.packs import ONTOLOGY_FILES  # noqa: E402


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def put(path: str, data: bytes, force: bool):
    if os.path.exists(path) and not force:
        with open(path, "rb") as f:
            if f.read() != data:
                raise SystemExit(f"{path} exists and differs; pass --force to replace it")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--standard", required=True, choices=sorted(ONTOLOGY_FILES))
    ap.add_argument("--ontology", required=True)
    ap.add_argument("--core", required=True)
    ap.add_argument("--exemptions", default=None)
    ap.add_argument("--doc", action="append", required=True, nargs=4, metavar=("ID", "PATH", "FORMAT", "TITLE"),
                    help="a pinned document: its id, its file, its format (md or rst) and its title")
    ap.add_argument("--section-map", default=None, dest="section_map")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "packs"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    base = os.path.join(a.out, a.standard + "-s3")
    for src, name in ((a.ontology, ONTOLOGY_FILES[a.standard]), (a.core, "core_rules.json"),
                      (a.exemptions, "core_exemptions.json"), (a.section_map, "section_map.json")):
        if src:
            with open(src, "rb") as f:
                put(os.path.join(base, name), f.read().replace(b"\r\n", b"\n") if name.endswith(".json") else f.read(), a.force)
    docs = []
    for did, path, fmt, title in a.doc:
        with open(path, "rb") as f:
            data = f.read().replace(b"\r\n", b"\n")
        if fmt not in ("md", "rst"):
            raise SystemExit(f"document {did}: format must be md or rst, not {fmt!r}")
        rel = os.path.join("documents", os.path.basename(path))
        put(os.path.join(base, rel), data, a.force)
        docs.append({"id": did, "title": title, "path": rel.replace(os.sep, "/"),
                     "format": fmt, "sha256": sha(data)})
    put(os.path.join(base, "documents.json"), (json.dumps({"schema": 1, "documents": docs}, indent=2) + "\n").encode(), a.force)
    print(f"pack written to {base}: " + ", ".join(f"{d['id']} ({d['format']}, {d['sha256'][:12]})" for d in docs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
