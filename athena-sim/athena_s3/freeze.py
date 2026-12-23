"""The freeze of Study 3: athena.freeze with the Study 3 code, the checkers and the registration added.

The fingerprint is that of Study 1 (harness version, code, pack, settings, HYPOTHESES.md, HYPOTHESES_v2.md) where the code
covers athena/*.py, athena_sim.py, vendor/output_validator.py, athena_s3/*.py, athena3.py and the kind inference of
athena_s2, and the pack part also holds
the SHA-256 of the benchmark folder's tasks.jsonl, of the documents, of the section table, of the core table and of the
exemptions (athena_s3.packs). Four keys are added: the version of this package, the SHA-256 of HYPOTHESES_v2_study3.md, the
SHA-256 of s3_rules.py (the checker of the non-naming rules) and the SHA-256 of the curation files that it loads.
A frozen file of Study 3 is verified on every key.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os

from athena import freeze as F1
from athena import pipeline as P1

from . import __version__

SIM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HYPOTHESES_S3 = os.path.join(os.path.dirname(SIM), "HYPOTHESES_v2_study3.md")
S3_KEYS = ("harness_s3_version", "hypotheses_s3_sha256", "checkers_sha256", "checker_curation_sha256")

_study1_code_hashes = F1.code_hashes
_study1_fingerprint = F1.fingerprint
_study1_verify = F1.verify


def code_hashes() -> dict:
    per = {k: v for k, v in _study1_code_hashes().items() if k != "ALL"}
    files = sorted(glob.glob(os.path.join(SIM, "athena_s3", "*.py"))) + [os.path.join(SIM, "athena3.py")]
    files += [os.path.join(SIM, "athena_s2", f) for f in ("__init__.py", "packs.py", "pipeline.py")]   # kind inference
    per.update({os.path.relpath(p, SIM).replace(os.sep, "/"): F1._sha_file(p) for p in files})
    per["ALL"] = hashlib.sha256(json.dumps(per, sort_keys=True).encode()).hexdigest()
    return per


def checkers_sha256() -> dict:
    """SHA-256 of s3_rules.py and of the curation files that it loads (the parser binding, the Python extractor and its fact types)."""
    from . import task
    d = P1.curation_dir()
    out = {"s3_rules.py": task.rules_sha256()}
    for f in ("tsbind.py", "facts.py", "lang_python.py", "libtsall.so"):
        p = os.path.join(d, f)
        if os.path.exists(p):
            with open(p, "rb") as fh:
                b = fh.read()
            out[f] = hashlib.sha256(b.replace(b"\r\n", b"\n") if f.endswith(".py") else b).hexdigest()
        else:
            out[f] = None
    return out


def fingerprint(args, pack) -> dict:
    fp = _study1_fingerprint(args, pack)
    fp["harness_s3_version"] = __version__
    fp["hypotheses_s3_sha256"] = F1._sha_file(HYPOTHESES_S3)
    cs = checkers_sha256()
    fp["checkers_sha256"] = cs["s3_rules.py"]
    fp["checker_curation_sha256"] = {k: v for k, v in cs.items() if k != "s3_rules.py"}
    return fp


def verify(frozen_path: str, args, pack) -> list:
    diffs = _study1_verify(frozen_path, args, pack)
    with open(frozen_path, "r", encoding="utf-8") as f:
        frozen = json.load(f)
    now = fingerprint(args, pack)
    for key in S3_KEYS:
        diffs += F1._diff(frozen.get(key), now.get(key), key + ".")
    return diffs
