#!/usr/bin/env python3
"""athena3 - Study 3 command line (HYPOTHESES_v2_study3): the commands of athena_sim.py on the nine Study 3 packs.

  python athena3.py packs [--corpus <root>]                    the packs and their tasks
  python athena3.py run|freeze|show|prompts --pack PAIR ...    as athena_sim.py (PAIR: godot-b4, dotnet-b5, mozilla-b5,
                                                               django-b5, odoo-b5, godot-b6, mozilla-b6, odoo-b6, django-b6)
  python athena3.py report runs/<run-id> [...] [--baseline none]

--task is taken from the pack (rename for B4 and B5, rewrite for B6). The benchmark of a pack is the folder written by
s3_export_bench.py, read from --corpus or from $ATHENA_S3_BENCH/<pair> (it holds tasks.jsonl); the ontology, the core table, the
documents and the section table are read from packs/<standard>-s3/ (or $ATHENA_S3_PACKS), made by tools/make_pack_s3.py.
Conditions: none, fulldoc, section, chunk, bm25, dense, graph. By default the kind comes from the benchmark (the meta
family). --no-oracle (the infer family, run with --conditions graph) infers it from the code; it is accepted for the naming
pairs (B4, B5) only. The grade of a run is core_ok_s3. Model pins (--model-pin): luna, gemini31fl,
qwen35_9b_or_s2, gemma4_s3, deepseek41f_s3 from ../models/model_pins_s3.json, the default pin file here. A freeze also records
athena_s3/*.py, this file, s3_rules.py and HYPOTHESES_v2_study3.md (athena_s3/freeze.py). See athena_s3/install.py for how the
Study 3 parts are connected to the Study 1 harness.

The benchmark folders and the run folders hold code of the pinned repositories: they are for use on this computer only; do not
commit or distribute them.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from athena_s3.install import install  # noqa: E402

install()

import athena_sim  # noqa: E402
from athena_s3 import packs as P  # noqa: E402

NEEDS_PACK = ("run", "freeze", "show", "prompts")


def list_packs(argv) -> int:
    root = argv[argv.index("--corpus") + 1] if "--corpus" in argv else None
    for name, (standard, benchmark, language, task) in P.S3_PAIRS.items():
        try:
            pack = P.load_pack(name, os.path.join(root, name) if root else None)
        except FileNotFoundError as e:
            print(f"{name}: not available ({e})")
            continue
        units = pack.units()
        strata = sorted({u.stratum for u in units})
        print(f"{name}: {pack.title}\n  {task} tasks: {len(units)} (dev={sum(u.split == 'dev' for u in units)} "
              f"test={sum(u.split == 'test' for u in units)}); strata: "
              + ", ".join(f"{s}={sum(u.stratum == s for u in units)}" for s in strata))
    return 0


def _option(argv, flag):
    for i, a in enumerate(argv):
        if a == flag and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith(flag + "="):
            return a.split("=", 1)[1]
    return None


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv else 2
    if argv[0] == "packs":
        return list_packs(argv[1:])
    if argv[0] in NEEDS_PACK:
        pack = _option(argv, "--pack")
        if pack is None:
            print(f"athena3 {argv[0]}: --pack is required ({', '.join(P.S3_PAIRS)})", file=sys.stderr)
            return 2
        if pack in P.S3_PAIRS:
            task = P.S3_PAIRS[pack][3]
            given = _option(argv, "--task")
            if given is not None and given != task:
                print(f"athena3 {argv[0]}: pack {pack} holds {task} tasks; --task {given} does not fit", file=sys.stderr)
                return 2
            if given is None:
                argv += ["--task", task]
    return athena_sim.main(argv)


if __name__ == "__main__":
    sys.exit(main())
