"""Connect the Study 3 parts to the Study 1 harness, inside the calling process only.

The Study 1 runner and command line (athena/runner.py, athena_sim.py) look these names up when they run, so replacing
them here makes `athena_sim.main` run Study 3 without a change to any Study 1 file:

  athena.runner / athena_sim   load_pack -> athena_s3.packs.load_pack; Retriever -> RetrieverS3 (adds `section`, and the
                               graph condition for CodeRule nodes); CONDITIONS, DEFAULT_CONDITIONS -> those of Study 3;
                               get_units, make_prompt, unit_inputs -> the tasks of Study 3; the pack choices -> the nine pairs
  athena.runner                run_trial (Study 1 trial + the fields of Study 3), parse_completion, grade_rename,
                               grade_comment (-> the rewrite grader), make_backend (mock stand-ins for the tasks of Study 3)
  athena.report / athena_sim   write_reports -> athena_s3.report (core_ok_s3 tables)
  athena.pipeline              check_pack -> allows --no-oracle on the naming pairs only; curation_fingerprint, VERSION
                               -> athena_s2.pipeline
  athena.runner / athena_sim   oracle_free_kind -> the Study 2 inference (athena_s2.pipeline), unchanged
  athena.freeze                code_hashes, fingerprint, verify -> athena_s3.freeze
  athena.pins                  DEFAULT_PINS -> models/model_pins_s3.json (the Study 3 panel; --pins still overrides it)
  athena_sim.add_common        --task rename|rewrite, --pack one of the nine pairs, --per-language default 0 (all)

Everything else (the rename prompt, the call to the model, parsing of the naming answer, the graders of Study 1, the
test-split guard and the ledger) is the Study 1 code.
"""
from __future__ import annotations

import os

PINS_S3 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models",
                                        "model_pins_s3.json"))
_installed = False


def install() -> None:
    global _installed
    if _installed:
        return
    import athena_sim as SIM
    from athena import freeze as FZ
    from athena import pins as PN
    from athena import pipeline as PL
    from athena import report as RP
    from athena import runner as RN
    from athena_s2 import pipeline as P2

    from . import freeze as F3
    from . import packs, report, retrieval, task

    for mod in (RN, SIM):
        mod.load_pack = packs.load_pack
        mod.Retriever = retrieval.RetrieverS3
        mod.CONDITIONS = retrieval.CONDITIONS
        mod.get_units = task.get_units
        mod.make_prompt = task.make_prompt
        mod.oracle_free_kind = P2.oracle_free_kind
    RN.unit_inputs = task.unit_inputs
    RN.run_trial = task.run_trial
    RN.parse_completion = task.parse_completion
    RN.grade_rename = task.grade_rename
    RN.grade_comment = task.grade_rewrite
    RN.make_backend = task.make_backend
    SIM.DEFAULT_CONDITIONS = retrieval.DEFAULT_CONDITIONS
    SIM.VOL2_PACKS = tuple(packs.S3_PAIRS)
    SIM.ONTOLOGY_VARIANTS = ("human",)
    RP.write_reports = report.write_reports
    SIM.write_reports = report.write_reports
    PL.check_pack = task.check_pack
    PL.curation_fingerprint = P2.curation_fingerprint
    PL.VERSION = P2.VERSION
    FZ.code_hashes = F3.code_hashes
    FZ.fingerprint = F3.fingerprint
    FZ.verify = F3.verify
    PN.DEFAULT_PINS = PINS_S3

    study1_add_common = SIM.add_common

    def add_common(p):
        study1_add_common(p)
        acts = p._option_string_actions
        acts["--task"].choices = list(task.TASKS)
        acts["--pack"].choices = list(packs.S3_PAIRS)
        acts["--pack"].default = None
        acts["--pack"].required = True
        acts["--per-language"].default = 0
        acts["--per-language"].help = "tasks sampled per language, 0 = all (default 0, Study 3 runs every task of the split)"
        p.set_defaults(per_language=0, pack=None)

    SIM.add_common = add_common
    _installed = True
