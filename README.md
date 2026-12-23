# Athena-2 replication package

Replication package of "When Does Rule Selection Help LLMs Follow Project Coding Standards? Evidence from Real Violations in Open-Source Projects".
It holds the harness, the registered hypotheses and their freeze, the ontologies, the model pins, the trial
records of every run, the benchmark files, and the scripts and outputs of the analyses.

## Contents

- HYPOTHESES_v2.md: the registered hypotheses and analysis plan; its hash is stored in every freeze file.
- ADDENDUM_v2.md: the analysis steps added after the freeze (A1 to A14).
- athena-sim/: the harness; packs/ (human and LLM-drafted ontologies, core rules, the prompt used to draft them);
  frozen_*.json and their ledgers; runs/ (test_*, canary_*, pilot_*); the analysis scripts; tests/.
- athena-corpus/: pins/ (commit, path and git blob identifier of every file), curation/ (including
  tools/fetch_corpus_pins.py and tools/export_tasks.py), corpus_index.tsv.
- models/: model_pins.json (request settings of the hosted models, file hashes of the local models) and README.md.
- ontology/, standards/: the ontology schema and loader, and the pinned standard documents with their licenses.
- benchmark/: the benchmark of each pack (100 tasks per pack: 30 development, 70 test). The curation report is benchmark/CURATION_REPORT.md.
- analysis/: outputs of the analyses (renames.csv, renames_all.csv, h6.md, dose.md, dose.json, and the tables).
- LICENSE, THIRD_PARTY_NOTICES.md, SHA256SUMS.txt.

## Not included

The source files of the three repositories. The corpus is rebuilt from the pinned commits:

    python3 athena-corpus/curation/tools/fetch_corpus_pins.py --out corpus_v2

Every fetched file is checked against the git blob identifier recorded in athena-corpus/pins/. The script needs git
and network access on the first run. Odoo (LGPL-3.0) is distributed as commit, path and script only.

## Checking the package

    sha256sum -c SHA256SUMS.txt

## Reproducing the analyses (no API key needed)

Run from athena-sim/. The trial records of the test runs are in runs/test_<pack>_<model>_<meta|llm|infer>/trials.jsonl.

    export ATHENA_V2_BENCH=../benchmark
    python3 athena_sim.py report runs/test_*
    python3 analyse_confirmatory.py runs/test_* --models luna,gemini,qwen3.5-9b,gemma-4
    python3 analyse_secondary.py h2 runs/test_*_meta
    python3 analyse_secondary.py h4 --human runs/test_*_meta --llm runs/test_*_llm --agreement-root
    python3 analyse_secondary.py h5 --metadata runs/test_*_meta --inferred runs/test_*_infer
    python3 analyse_secondary.py h6 --labels ../analysis/renames.csv
    python3 analyse_secondary.py dose runs/test_*_meta

HYPOTHESES_v2.md (section 6) and ADDENDUM_v2.md (A1) explain the options. The labelled cases of the scope-aware check
are made by make_h6_labels.py; the hand-written conflict cases are in the same script.

## Running the models again

This needs API keys for the hosted models and a llama.cpp server for the two local models (models/README.md and
Appendix D of the paper). A test run refuses to start if a pinned file changed since its freeze, and a second run of
the test split needs --allow-rerun.

## Requirements

Python 3.12 or later (under Python 3.10, five Odoo files that hold 57 of the 1,680 units cannot be parsed),
networkx 3.4 or later, and git. The tree-sitter library athena-corpus/curation/libtsall.so is built for Linux x86-64;
its build script is in the same folder.

## Study 2 (registered amendment)

HYPOTHESES_v2_study2.md registers a second study of Vol. 2, written after the results of the registered study were known; it was added to this package before the benchmark of Study 2 was built. The additions to its plan are in ADDENDUM_study2.md (S2-A1 to S2-A14), and every command of Study 2 is in athena-sim/README_study2.md.

Study 2 adds: the harness (athena-sim/athena2_s2.py, athena-sim/athena_s2/); the packs (athena-sim/packs/godot-s2/, athena-sim/packs/dotnet-runtime-s2/); the benchmark construction (athena-corpus/curation/facets_s2.py, kind_infer_s2.py, tools/*_s2.py); the benchmark (benchmark/godot-s2/, benchmark/dotnet-runtime-s2/); the model pins (models/model_pins_s2.json, models/model_pins_s2_or.json); the frozen setups (athena-sim/frozen_*-s2_*.json with their ledgers); the runs (athena-sim/runs/s2dev_*, s2canary_*, s2test_*); the analysis (athena-sim/analyse_study2.py, analyse_s2_a12.py, analyse_s2_a13.py and their outputs in analysis/); and the tests (athena-sim/tests_s2/, athena-corpus/curation/tests_s2/).

The runs of qwen35_9b_s2 under s2test_ and s2canary_before_ are the local runs of Qwen3.5-9B that stopped when the serving machine failed; they are kept and are not read by the analysis, which uses the hosted runs of qwen35_9b_or_s2 (ADDENDUM_study2.md, S2-A11). To reproduce the analysis, run the commands of athena-sim/README_study2.md from athena-sim/ with ATHENA_S2_BENCH set to the folder benchmark/ of this package.

## Study 3 (registered amendment)

HYPOTHESES_v2_study3.md registers a third study of Vol. 2, written after the results of Studies 1 and 2 were known. It was added to this package after the task lists of Study 3 were confirmed and its development rounds were run, and before the freeze and the test runs; its status line lists the changes made after the development round of the meta family. athena-corpus/pins/study3_pins.json records the repositories, commits and documents of Study 3. athena-corpus/pins/study3_bench_sha256.txt records the SHA-256 and the number of lines of each confirmed task list. The task lists are not included, because they hold code of the pinned repositories. The harness, checkers, packs and analysis scripts of Study 3 were not yet in the package at that time; they were in commit 354a537d91c8b2ef44da5d886e97c7558a3c0fc2 of the authors' working repository, which is not public. No data, code or result of the earlier studies changes.

The freeze of Study 3 was added in version 1.12.0, before any model was run on the test part. athena-sim/frozen_s3/ holds the 70 frozen setups, one for each pair, model and condition family (45 meta, 25 infer). Each records the settings of one test run and the SHA-256 of the code, pins, pack, task list, checkers and registered hypotheses that the run uses; a test run refuses to start when one of them differs. The task-list hashes are those of athena-corpus/pins/study3_bench_sha256.txt. athena-sim/eligibility_study3.md records which pairs are in H1-S3, decided on the development part as Section 3.2 asks. The harness, checkers, packs, model pins and analysis scripts of Study 3 were still not in the package at that time; they were in commit cb55a515753d36464c504120ec84669dbd26df04 of the same non-public repository.

Version 1.13.0 adds the material and the results of Study 3:

- the harness (athena-sim/athena3.py, athena-sim/athena_s3/), the packs (athena-sim/packs/*-s3/), the checkers (s3_checkers/), the model pins (models/model_pins_s3.json) and the tests (athena-sim/tests_s3/);
- the builders of the task lists with their pools and dropped candidates (s3_build/), the confirmed lists and the reason of every removal (s3_confirmed/), and one table of the 711 confirmed tasks (athena-corpus/pins/study3_tasks.tsv);
- the behaviour check on Django: the coverage map (s3_covmap/), the tools, the controls and the results (s3_h3/);
- the runs (athena-sim/runs/s3dev_*, s3infer_*, s3canary_*, s3test_*) and the ledgers of the frozen setups;
- the analysis scripts, their outputs (analysis/study3.*, analysis/s3_*) and the steps specified after the freeze (ADDENDUM_study3.md).

The task lists and the runs of Study 3 are given without the code of the repositories. s3_build/s3_export_bench.py rebuilds the task lists from the pinned commits and checks every unit against its SHA-256. In the trial records the prompt, the raw answer, the reasoning text and the rewritten unit are replaced by their SHA-256; the proposed names, metrics, tokens, cost, provider and response identifier are kept. The registered analysis, H3-S3 and S3-A1 run from this package without an API key; S3-A2 and S3-A3 read the rewritten units and need runs made with the harness. The texts of the standards are fetched into the packs with standards/fetch_documents_s3.py. The commands are in athena-sim/README_study3.md.

## License

Code: MIT (LICENSE). Ontologies and standard documents: the license of the source document, and code excerpts: the
license of their repository (THIRD_PARTY_NOTICES.md).

## Additional analyses after the freeze
ADDENDUM_v2.md records every step taken after the freeze (A1-A14). Eight of them have their own scripts, and one further script draws the figures of the paper:
  python3 count_godot_prefix.py runs/test_godot_*_meta    (A8)
  python3 analyse_a9.py --meta runs/test_*_meta --llm runs/test_*_llm --labels ../analysis/renames_all.csv --out ../analysis/a9.md --json ../analysis/a9.json    (A9)
  python3 repair_baseline.py --meta runs/test_*_meta --out ../analysis/a10.md --json ../analysis/a10.json    (A10)
  python3 analyse_a11.py --meta runs/test_*_meta --out ../analysis/a11.md --json ../analysis/a11.json    (A11)
  python3 analyse_a12.py --meta runs/test_*_meta --llm runs/test_*_llm --out ../analysis/a12.md --json ../analysis/a12.json    (A12)
  python3 analyse_a13.py --meta runs/test_*_meta --infer runs/test_*_infer --canary runs/canary_before_* runs/canary_after_* --supplementary runs/pilot_tank* --anchors runs/anchor_* --out ../analysis/a13.md --json ../analysis/a13.json    (A13)
  python3 analyse_a14.py --meta runs/test_*_meta --out ../analysis/a14.md --json ../analysis/a14.json    (A14)
  python3 make_figures.py --out ../figures    (the four data figures of the paper)
The commands are run in athena-sim/. Their outputs are in analysis/ (a9.md, a9.json, a10.md, a10.json, a11.md, a11.json, a12.md, a12.json, a13.md, a13.json, a14.md, a14.json).
  python3 make_blind_sheet.py --out-dir DIR    and    python3 score_blind.py --sheet SHEET --key KEY --report REPORT    (A7)
The files of the review of the verdicts of core_ok are in analysis/blind*/. Only the third round is used as evidence; the first two rounds are kept for the record (ADDENDUM_v2.md, A7).
The labels of A14 are in analysis/a14_rule_sources.csv. They were given in a form that mark_a14.py makes and reads
(python3 mark_a14.py --make-form FORM.xlsx, then --read-form FORM.xlsx; the form needs openpyxl), and the same
script can be answered in the terminal (python3 mark_a14.py). python3 analyse_a14.py --check validates the labels and
looks up their quotes in the pinned documents when standards/src exists (fetch_standards.py).
