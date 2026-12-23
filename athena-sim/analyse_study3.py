#!/usr/bin/env python3
"""analyse_study3 - the analysis of Study 3 (HYPOTHESES_v2_study3.md, Sections 2, 3, 3.1, 3.2 and 5) across run folders.

  python3 analyse_study3.py runs/s3dev_* runs/s3test_* [--canary runs/s3canary_*] [--out study3.md] [--json study3.json]

Give the run folders of the development round (eligibility, Section 3.2) and of the test round (H1-S3 to H5-S3 and the
reports), both families (meta and infer) and every model; not the canary runs, which share their keys with the
development round. The family of a run is read from its config.json (no_oracle: infer) and the trials of an infer run
get the condition graph[infer]. The file is outside athena_s3/ and athena3.py, so it is not part of the code hash of
the freeze; it reads trials and writes a report, and runs no model.

What it computes (the unit of every comparison is the task: the mean of core_ok_s3 over its rounds, paired with the
other condition on the same task):

* eligibility (Section 3.2): a pair is included in H1-S3 if its test part holds at least 20 tasks, it is not a
  descriptive pair (Odoo B5) and the mean core_ok_s3 of condition none on its development tasks, over the models, is
  below 0.90; --included replaces the rule (and the report says so);
* H1-S3: selection (graph, kind from metadata) against none on the test tasks, per included pair and model; exact
  two-sided sign test; one Holm family over exactly these tests (at most 8 pairs x 5 models = 40); the smallest number
  of tasks with a non-zero difference that can reach the threshold is given;
* H2-S3: selection against fulldoc and against section, cluster-bootstrap 95% interval, margin 2 pp, and against
  chunk (TF-IDF), bm25 and dense with the exact sign test and one Holm family; one verdict per (pair, model) cell,
  summarised as in HYPOTHESES_v2 Section 2.4 (over the candidate pairs and over the included pairs);
* H5-S3 (exploratory): selection with the kind inferred from the code (graph[infer]) against selection with the kind
  from metadata, cluster-bootstrap 95% interval, margin 5 pp; infer runs exist for B4 and B5 only (no construct kind is
  inferred for B6), so only those pairs have rows;
* H4-S3 (descriptive): on the B4 tasks, the share of exact matches with the developer's name by condition and model,
  for all tasks, for the renames made by developers and for those applied by a tool; no test;
* the gain of selection against zero-shot compliance (Spearman, as H2 of Study 1), for every pair and pooled
  (exploratory);
* the reports of Section 5: results by stratum (the rules G1, O2 and J2 are not reported by rule: pair level only), B4
  with and without the commit applied by a tool, Mozilla B5 by group of directories, the failure reasons of the
  rewrite tasks, trials that ended at the output limit, the checkpoint field of the responses against the pin
  (--pins), the candidates dropped by the builders by reason code (--dropped-dir), the drift check of the canary runs.
  H3-S3 (the behaviour check on Django) and the age of the code are not part of this file.

Records. When a key has more than one record without an error, the first by time stamp is used (--keep last uses the
last), and the others are counted as duplicates; a key whose records all carry an error is counted and left out; lines
that are not JSON are counted. Intervals resample source files (the field `file` of a trial, else `path`) with the
resamples and the seed of Study 1. The statistics are those of Studies 1 and 2 (athena.confirmatory, athena.secondary,
athena.report), unchanged. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

SIM = os.path.dirname(os.path.abspath(__file__))
if SIM not in sys.path:
    sys.path.insert(0, SIM)

from athena import confirmatory as C  # noqa: E402
from athena import secondary as S  # noqa: E402
from athena.report import holm, mcnemar_p, mean, sign_test_p  # noqa: E402

PAIRS = ("godot-b4", "dotnet-b5", "mozilla-b5", "django-b5", "odoo-b5",
         "godot-b6", "mozilla-b6", "odoo-b6", "django-b6")
DESCRIPTIVE = ("odoo-b5",)                                   # Section 3.1: the Odoo B5 pool is descriptive
CANDIDATES = tuple(p for p in PAIRS if p not in DESCRIPTIVE)  # the 8 pairs that may enter H1-S3
PANEL = ("luna", "gemini31fl", "qwen35_9b_or_s2", "gemma4_s3", "deepseek41f_s3")
SELECTION = "graph"
INFER = "graph[infer]"
NONE = "none"
FULLDOC = "fulldoc"
SECTION = "section"
RETRIEVAL = C.RETRIEVAL_BASELINES                            # chunk (TF-IDF), bm25, dense
COND_ORDER = (NONE, FULLDOC, SECTION, "chunk", "bm25", "dense", SELECTION, INFER)
MIN_TEST = 20                                                # Section 1.3: size floor of a pair
THRESHOLD = C.ELIGIBILITY_THRESHOLD                          # Section 3.2: 0.90
MARGIN_H2 = 0.02
MARGIN_H5 = 0.05
METRIC = "core_ok_s3"
LIMIT_FINISH = "length"
POOLED_ONLY = ("G1", "O2", "J2")                             # Section 1.3: reported at the level of the pair
MOZILLA_GROUP = ("dom/media/", "dom/xslt/", "parser/html/", "accessible/windows/")   # Section 5
VERDICT = {"non-inferior": "supported", "inferior": "clearly against", "inconclusive": "inconclusive"}
IDENTITY = ("model", "provider", "system_fingerprint")
DEFAULT_PINS = os.path.join(os.path.dirname(SIM), "models", "model_pins_s3.json")


# --------------------------------------------------------------------------------------------------------- records

def run_args(run_dir: str) -> dict:
    try:
        with open(os.path.join(run_dir, "config.json"), "r", encoding="utf-8") as f:
            return (json.load(f) or {}).get("args") or {}
    except (OSError, ValueError, AttributeError):
        return {}


def read_runs(run_dirs, keep: str = "first") -> tuple:
    """Return (records, runs, error_keys): one record per key; `runs` has the counts of each run folder."""
    if keep not in ("first", "last"):
        raise ValueError("keep must be first or last")
    groups: dict = defaultdict(list)
    runs = []
    order = 0
    for d in run_dirs:
        args = run_args(d)
        if args.get("ontology_variant", "human") not in (None, "human"):
            raise ValueError(f"{d}: Study 3 has only the human ontology")
        family = "infer" if args.get("no_oracle") else "meta"
        info = {"run": os.path.basename(os.path.normpath(d)), "family": family, "pin": args.get("model_pin"),
                "backend": args.get("backend"), "pack": args.get("pack"), "lines": 0, "corrupt": 0, "records": 0, "error_records": 0}
        with open(os.path.join(d, "trials.jsonl"), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                info["lines"] += 1
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    info["corrupt"] += 1
                    continue
                if not isinstance(r, dict) or not r.get("key"):
                    info["corrupt"] += 1
                    continue
                r["run_dir"] = info["run"]
                r["family"] = family
                r["pin"] = info["pin"] or r.get("backend")
                key = r["key"]
                if family == "infer":
                    r["condition_base"] = r.get("condition")
                    r["condition"] = f"{r.get('condition')}[infer]"
                    key = f"{key}|infer"
                info["records"] += 1
                info["error_records"] += bool(r.get("error"))
                order += 1
                groups[key].append((str(r.get("ts") or ""), order, r))
        runs.append(info)
    recs, error_keys = [], []
    dup: Counter = Counter()
    for key, items in groups.items():
        ok = sorted((x for x in items if not x[2].get("error")), key=lambda x: (x[0], x[1]))
        if not ok:
            error_keys.append(key)
            continue
        chosen = ok[0] if keep == "first" else ok[-1]
        recs.append(chosen[2])
        for x in ok:
            if x is not chosen:
                dup[x[2]["run_dir"]] += 1
    for info in runs:
        info["duplicates_not_used"] = dup.get(info["run"], 0)
    return recs, runs, sorted(error_keys)


def metrics(r: dict) -> dict:
    return r.get("metrics") or {}


def cluster_of(r: dict) -> str:
    return r.get("file") or r.get("path") or r.get("snippet_id") or r["unit_id"]


def cond_rank(c) -> int:
    return COND_ORDER.index(c) if c in COND_ORDER else 99


def pin_order(pins) -> list:
    return sorted(pins, key=lambda p: (PANEL.index(p) if p in PANEL else 99, str(p)))


def pair_rank(p) -> int:
    return PAIRS.index(p) if p in PAIRS else 99


def build_index(recs: list, model_field: str = "pin") -> tuple:
    """idx[(split, pair, model, condition)][unit_id] = [core_ok_s3 as 0/1 per repeat]; clusters[(pair, unit_id)] = the
    source file of the task. Rename and rewrite tasks are both used; a trial without the metric is not counted."""
    idx: dict = defaultdict(lambda: defaultdict(list))
    clusters: dict = {}
    for r in recs:
        v = metrics(r).get(METRIC)
        if v is None:
            continue
        key = (r.get("split"), r.get("pack"), r.get(model_field), r.get("condition"))
        idx[key][r["unit_id"]].append(1.0 if v else 0.0)
        clusters[(r.get("pack"), r["unit_id"])] = cluster_of(r)
    return idx, clusters


def units_by(recs: list, split: str) -> dict:
    out: dict = defaultdict(set)
    for r in recs:
        if r.get("split") == split:
            out[r.get("pack")].add(r["unit_id"])
    return out


def restrict(d: dict, units) -> dict:
    return {u: v for u, v in d.items() if u in units}


# ------------------------------------------------------------------------------------------------------ eligibility

def eligibility(idx: dict, test_units: dict, pairs, descriptive=DESCRIPTIVE, min_test: int = MIN_TEST,
                threshold: float = THRESHOLD) -> list:
    """Section 3.2 and the size floor of Section 1.3, one row per pair."""
    base = {e["pack"]: e for e in C.eligibility(idx, pairs, NONE, threshold)}
    out = []
    for pair in pairs:
        e = dict(base[pair])
        n_test = len(test_units.get(pair, ()))
        why = []
        if pair in descriptive:
            why.append("descriptive pair")
        if n_test < min_test:
            why.append(f"{n_test} test tasks, below {min_test}")
        if e["value"] is None:
            why.append("no dev data")
        elif e["value"] >= threshold:
            why.append(f"zero-shot {100 * e['value']:.1f}% is not below {100 * threshold:.0f}%")
        included = not why
        out.append(dict(e, pair=pair, test_tasks=n_test, included=included, reasons=why,
                        eligible=None if e["value"] is None else included))
    return out


def min_tasks_all_positive(n_tests: int, alpha: float = C.ALPHA) -> int | None:
    """The smallest number of tasks with a non-zero difference, all positive, whose exact two-sided sign test reaches
    alpha / n_tests (the smallest p of a Holm family of n_tests)."""
    if n_tests <= 0:
        return None
    for n in range(1, 200):
        if sign_test_p(n, 0) < alpha / n_tests:
            return n
    return None


def h1(idx: dict, included, models=None) -> dict:
    rows = C.h1(idx, included, SELECTION, NONE)
    panel = list(models) if models else list(PANEL)
    expected = [(p, m) for p in included for m in panel]
    have = {(r["pack"], r["model"]) for r in rows}
    missing = [list(x) for x in expected if x not in have]
    n_family = len(included) * len(panel)
    # The registered family is every included pair x every model (Section 3.1). A cell without data counts as a test
    # with p = 1, so that a partial run is not adjusted over a smaller family than the one registered.
    for row, ap in zip(rows, holm([r["p"] for r in rows] + [1.0] * len(missing))):
        row["p_holm"] = ap
        row["supports"] = ap < C.ALPHA and row["mean_diff_pp"] > 0
    return {"rows": rows, "expected_tests": len(expected), "tests": len(rows),
            "missing_cells": missing,
            "min_tasks_all_positive": min_tasks_all_positive(n_family or len(rows)),
            "supporting": sum(r["supports"] for r in rows)}


# ------------------------------------------------------------------------------------------------ H2-S3, H5-S3

def summarise(verdicts: list) -> str:
    if not verdicts:
        return "no data"
    if all(v == "supported" for v in verdicts):
        return "supported"
    if any(v == "clearly against" for v in verdicts):
        return "not supported"
    return "inconclusive"


def h2(idx, clusters, pairs, included, b, seed, margin=MARGIN_H2) -> dict:
    ni = {ref: C.h3_noninferiority(idx, clusters, pairs, SELECTION, ref, margin, b, seed) for ref in (FULLDOC, SECTION)}
    rt = C.h3_retrieval(idx, pairs, SELECTION, RETRIEVAL)
    cells_key = sorted({(r["pack"], r["model"]) for rows in ni.values() for r in rows}
                       | {(r["pack"], r["model"]) for r in rt},
                       key=lambda k: (pair_rank(k[0]), PANEL.index(k[1]) if k[1] in PANEL else 99, str(k[1])))
    cells = []
    for pair, model in cells_key:
        v = {}
        for ref in (FULLDOC, SECTION):
            row = next((r for r in ni[ref] if (r["pack"], r["model"]) == (pair, model)), None)
            v[ref] = None if row is None else row["verdict"]
        ret = [x for x in rt if (x["pack"], x["model"]) == (pair, model)]
        higher_all = len(ret) == len(RETRIEVAL) and all(x["higher"] for x in ret)
        if "inferior" in v.values():
            cell = "clearly against"
        elif v[FULLDOC] == "non-inferior" and v[SECTION] == "non-inferior" and higher_all:
            cell = "supported"
        else:
            cell = "inconclusive"
        cells.append({"pack": pair, "model": model, "fulldoc": v[FULLDOC], "section": v[SECTION],
                      "higher_than_all_retrieval": higher_all, "n_retrieval": len(ret), "cell": cell})
    inc = set(included)
    return {"margin_pp": 100 * margin, "fulldoc": ni[FULLDOC], "section": ni[SECTION], "retrieval": rt, "cells": cells,
            "summary": summarise([c["cell"] for c in cells]),
            "summary_included": summarise([c["cell"] for c in cells if c["pack"] in inc])}


def h5(idx, clusters, pairs, included, b, seed, margin=MARGIN_H5) -> dict:
    rows = S.contrast(idx, idx, clusters, pairs, INFER, SELECTION, b=b, seed=seed)
    for row in rows:
        row["verdict"] = S.verdict_noninferior(row["ci_low_pp"] / 100, row["ci_high_pp"] / 100, margin)
        row["cell"] = VERDICT.get(row["verdict"], row["verdict"])
    inc = set(included)
    return {"margin_pp": 100 * margin, "rows": rows, "summary": summarise([r["cell"] for r in rows]),
            "summary_included": summarise([r["cell"] for r in rows if r["pack"] in inc])}


def zero_shot(idx, pairs) -> dict:
    """Spearman correlation of zero-shot compliance and (selection - none), for every pair and pooled."""
    per_pair = {p: S.h2(idx, [p], SELECTION, NONE) for p in pairs}
    return {"pooled": S.h2(idx, list(pairs), SELECTION, NONE),
            "per_pair": {p: v for p, v in per_pair.items() if v["n_cells"]}}


def selection_vs_none(idx, pairs, units_of=None) -> list:
    """Selection against none per (pair, model) with the counts of the sign test (descriptive; p not adjusted)."""
    rows = []
    for pair in pairs:
        for model in C.models_of(idx, pair):
            a = C._cell(idx, pair, model, SELECTION)
            n = C._cell(idx, pair, model, NONE)
            if units_of is not None:
                a, n = restrict(a, units_of), restrict(n, units_of)
            units, deltas, up, dn, tie = C.paired(a, n)
            if not units:
                continue
            nm = C.unit_means(n)
            am = C.unit_means(a)
            rows.append({"pack": pair, "model": model, "units": len(units), "none": mean([nm[u] for u in units]),
                         "selection": mean([am[u] for u in units]), "mean_diff_pp": 100 * mean(deltas),
                         "up": up, "down": dn, "tie": tie, "p": sign_test_p(up, dn)})
    return rows


# ---------------------------------------------------------------------------------------------------- the reports

def task_mean(pairs):
    by = defaultdict(list)
    for u, v in pairs:
        if v is None:
            continue
        by[u].append(float(v))
    return sum(sum(v) / len(v) for v in by.values()) / len(by) if by else None


def mean_of(recs, field):
    return mean([r.get(field) for r in recs if r.get(field) is not None])


def cell_table(recs_cmp) -> list:
    by = defaultdict(list)
    for r in recs_cmp:
        by[(r["pack"], r["pin"], r["condition"])].append(r)
    rows = []
    for (pair, pin, cond), rs in by.items():
        hits = [(r.get("retrieval") or {}).get("core_hit", (r.get("retrieval") or {}).get("hit")) for r in rs]
        hits = [h for h in hits if h is not None]
        costs = [r.get("cost_usd") for r in rs if r.get("cost_usd") is not None]
        rows.append({"pack": pair, "model": pin, "condition": cond, "tasks": len({r["unit_id"] for r in rs}),
                     "trials": len(rs),
                     "core_ok_s3": task_mean([(r["unit_id"], metrics(r).get(METRIC)) for r in rs]),
                     "parsed": task_mean([(r["unit_id"], metrics(r).get("parse_ok")) for r in rs]),
                     "exact_match": task_mean([(r["unit_id"], metrics(r).get("exact_match")) for r in rs]),
                     "retrieval_hit": (sum(bool(h) for h in hits) / len(hits)) if hits else None,
                     "prompt_tokens": mean_of(rs, "prompt_tokens"), "completion_tokens": mean_of(rs, "completion_tokens"),
                     "cost_usd": sum(costs) if costs else None,
                     "at_limit": sum(r.get("finish") == LIMIT_FINISH for r in rs)})
    pins = pin_order({r["model"] for r in rows})
    return sorted(rows, key=lambda r: (pair_rank(r["pack"]), pins.index(r["model"]), cond_rank(r["condition"]),
                                       r["condition"]))


def stratum_table(recs_cmp, idx) -> list:
    """Tasks by pair and stratum (kind for B4 and B5, rule for B6) and, where the rule may be reported on its own, the
    mean over the models of core_ok_s3 for none and selection."""
    units: dict = defaultdict(set)
    for r in recs_cmp:
        units[(r["pack"], r.get("stratum") or r.get("kind"))].add(r["unit_id"])
    rows = []
    for (pair, st), us in sorted(units.items(), key=lambda kv: (pair_rank(kv[0][0]), str(kv[0][1]))):
        pooled = pair.endswith("-b6") and st in POOLED_ONLY
        row = {"pack": pair, "stratum": st, "tasks": len(us), "pair_level_only": pooled, NONE: None, SELECTION: None}
        if not pooled:
            for cond in (NONE, SELECTION):
                vals = []
                for model in C.models_of(idx, pair):
                    um = C.unit_means(C._cell(idx, pair, model, cond))
                    vs = [v for u, v in um.items() if u in us]
                    if vs:
                        vals.append(mean(vs))
                row[cond] = mean(vals)
        rows.append(row)
    return rows


def reasons_table(recs_cmp) -> list:
    """The failure reasons of the rewrite tasks by pair and condition (all models pooled; a trial can have several)."""
    by = defaultdict(list)
    for r in recs_cmp:
        if r.get("task") == "rewrite":
            by[(r["pack"], r["condition"])].append(r)
    rows = []
    for (pair, cond), rs in by.items():
        cnt = Counter(x.split(":")[0] if str(x).startswith("new_violation") else x
                      for r in rs for x in (metrics(r).get("reasons") or []))
        rows.append({"pack": pair, "condition": cond, "trials": len(rs),
                     "unchanged": sum(bool(metrics(r).get("unchanged")) for r in rs), "reasons": dict(sorted(cnt.items()))})
    return sorted(rows, key=lambda r: (pair_rank(r["pack"]), cond_rank(r["condition"]), r["condition"]))


def b4_report(recs_cmp, idx, pair: str = "godot-b4") -> dict:
    """H4-S3 (descriptive) and B4 with and without the commit applied by a tool."""
    rs = [r for r in recs_cmp if r.get("pack") == pair]
    if not rs:
        return {"pair": pair, "exact": [], "origin": []}
    origin = {r["unit_id"]: (r.get("injection") or "unknown") for r in rs}
    groups = {"all": set(origin), "developer": {u for u, o in origin.items() if o == "developer"},
              "tool": {u for u, o in origin.items() if o == "tool"}}
    exact = []
    by = defaultdict(list)
    for r in rs:
        by[(r["pin"], r["condition"])].append(r)
    for (pin, cond), xs in by.items():
        for g, us in groups.items():
            ys = [r for r in xs if r["unit_id"] in us]
            if not ys:
                continue
            exact.append({"model": pin, "condition": cond, "group": g, "tasks": len({r["unit_id"] for r in ys}),
                          "exact_match": task_mean([(r["unit_id"], metrics(r).get("exact_match")) for r in ys])})
    pins = pin_order({e["model"] for e in exact})
    exact.sort(key=lambda e: (pins.index(e["model"]), cond_rank(e["condition"]), e["condition"],
                              ("all", "developer", "tool").index(e["group"])))
    origin_rows = []
    for g in ("developer", "tool"):
        for row in selection_vs_none(idx, [pair], groups[g]):
            origin_rows.append(dict(row, group=g))
    return {"pair": pair, "units_by_group": {g: len(us) for g, us in groups.items()}, "exact": exact,
            "origin": origin_rows}


def mozilla_groups(recs_cmp, idx, pair: str = "mozilla-b5") -> dict:
    """Section 5: the results of Mozilla B5 by group of directories, as a sensitivity analysis (descriptive)."""
    path = {r["unit_id"]: (r.get("path") or "") for r in recs_cmp if r.get("pack") == pair}
    if not path:
        return {"pair": pair, "groups": {}, "rows": []}
    named = {u for u, p in path.items() if p.startswith(MOZILLA_GROUP)}
    groups = {"four directories": named, "all others": set(path) - named}
    rows = []
    for g, us in groups.items():
        for row in selection_vs_none(idx, [pair], us):
            rows.append(dict(row, group=g))
    return {"pair": pair, "directories": list(MOZILLA_GROUP), "groups": {g: len(us) for g, us in groups.items()},
            "rows": rows}


def coverage(recs_cmp) -> list:
    """Cells with fewer tasks than the largest cell of the same pair: a run that is not complete."""
    n: dict = defaultdict(set)
    for r in recs_cmp:
        n[(r["pack"], r["pin"], r["condition"])].add(r["unit_id"])
    top: dict = defaultdict(int)
    for (pair, _m, _c), us in n.items():
        top[pair] = max(top[pair], len(us))
    return [{"pack": pair, "model": m, "condition": c, "tasks": len(us), "of": top[pair]}
            for (pair, m, c), us in sorted(n.items(), key=lambda kv: (pair_rank(kv[0][0]), str(kv[0][1]), cond_rank(kv[0][2])))
            if len(us) < top[pair]]


def identity_check(recs, pins_path: str | None = DEFAULT_PINS) -> dict:
    """The model field of the responses against the checkpoint of the pin (models whose pin has a dated snapshot)."""
    try:
        with open(pins_path, "r", encoding="utf-8") as f:
            models = (json.load(f) or {}).get("models") or {}
    except (OSError, ValueError, TypeError):
        return {"available": False, "models": []}
    by = defaultdict(list)
    for r in recs:
        by[r.get("pin")].append(r)
    rows = []
    for pin in pin_order(by):
        expected = ((models.get(pin) or {}).get("identity") or {}).get("dated_snapshot")
        seen = Counter(str(r.get("model")) for r in by[pin])
        rows.append({"model": pin, "expected": expected, "trials": len(by[pin]),
                     "different": None if expected is None else sum(v for k, v in seen.items() if k != expected),
                     "response_models": dict(seen.most_common(6))})
    return {"available": True, "models": rows}


def dropped_counts(dirs) -> list:
    """The candidates dropped by the builders, by pair and reason code (the files <pair>_dropped.tsv)."""
    out = []
    for d in dirs or ():
        if not os.path.isdir(d):
            raise ValueError(f"{d}: not a folder")
        for name in sorted(os.listdir(d)):
            if not name.endswith("_dropped.tsv"):
                continue
            cnt: Counter = Counter()
            with open(os.path.join(d, name), "r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f, delimiter="\t"):
                    cnt[row.get("reason") or "?"] += 1
            for reason, k in sorted(cnt.items()):
                out.append({"pack": name[:-len("_dropped.tsv")], "source": os.path.basename(os.path.normpath(d)),
                            "reason": reason, "candidates": k})
    return out


# ------------------------------------------------------------------------------------------------------- drift

def read_canary(canary_dirs, keep: str = "first") -> dict:
    """The records of the canary runs, each run folder read on its own, with the side (before, after)."""
    recs, runs = [], []
    for d in canary_dirs or ():
        base = os.path.basename(os.path.normpath(d))
        side = "before" if "canary_before" in base else ("after" if "canary_after" in base else None)
        if side is None:
            raise ValueError(f"{d}: the name of a canary run folder holds canary_before or canary_after")
        rs, info, _err = read_runs([d], keep)
        for r in rs:
            r["canary_side"] = side
        recs.extend(rs)
        runs.extend(info)
    return {"records": recs, "runs": runs}


def output_of(r: dict):
    m = metrics(r)
    if m.get("suggested") is not None:
        return str(m["suggested"])
    p = r.get("parsed")
    if isinstance(p, dict) and p.get("code") is not None:
        return hashlib.sha256(str(p["code"]).encode("utf-8")).hexdigest()
    return None


def drift(canary: dict | None, recs_cmp, pairs, model_field: str = "pin") -> dict:
    """HYPOTHESES_v2 Section 2.1 on the canary runs: per model, core_ok_s3 of the units present in both runs before
    and after, the exact McNemar test, the share of identical outputs, and the identity fields of the first and the
    last trial by time stamp. A model is flagged if the identity changed or the McNemar p is below 0.05."""
    if not canary or not canary.get("records"):
        return {"available": False, "models": [], "flagged": []}
    sides = defaultdict(lambda: {"before": {}, "after": {}})
    trials = defaultdict(list)
    for r in canary["records"]:
        if r.get("pack") in pairs and r.get("condition") == NONE:
            sides[r.get(model_field)][r["canary_side"]][(r["pack"], r["unit_id"])] = r
            trials[r.get(model_field)].append(r)
    for r in recs_cmp:
        if r.get(model_field) in sides:
            trials[r.get(model_field)].append(r)
    rows = []
    for model in pin_order(sides):
        bef, aft = sides[model]["before"], sides[model]["after"]
        keys = sorted(set(bef) & set(aft), key=str)
        ob = [bool(metrics(bef[k]).get(METRIC)) for k in keys]
        oa = [bool(metrics(aft[k]).get(METRIC)) for k in keys]
        down = sum(x and not y for x, y in zip(ob, oa))
        up = sum(y and not x for x, y in zip(ob, oa))
        p = mcnemar_p(down, up) if keys else None
        ordered = sorted(trials[model], key=lambda r: str(r.get("ts") or ""))
        ident = [tuple(str(r.get(f)) for f in IDENTITY) for r in ordered]
        changed = bool(ident) and ident[0] != ident[-1]
        same = [output_of(bef[k]) == output_of(aft[k]) for k in keys if output_of(bef[k]) is not None]
        rows.append({"model": model, "units": len(keys), "units_by_pair": dict(Counter(k[0] for k in keys)),
                     "before_only": len(set(bef) - set(aft)), "after_only": len(set(aft) - set(bef)),
                     "before": mean([float(x) for x in ob]), "after": mean([float(x) for x in oa]),
                     "down": down, "up": up, "mcnemar_p": p, "same_output": (sum(same) / len(same)) if same else None,
                     "first_identity": list(ident[0]) if ident else None,
                     "last_identity": list(ident[-1]) if ident else None,
                     "distinct_identities": [list(x) for x in sorted(set(ident))], "identity_changed": changed,
                     "flagged": bool(changed or (p is not None and p < C.ALPHA))})
    return {"available": True, "models": rows, "flagged": [r["model"] for r in rows if r["flagged"]],
            "runs": canary.get("runs", [])}


# -------------------------------------------------------------------------------------------------------- analysis

def compare(recs_cmp, included, pairs, b, seed, model_field="pin", models=None) -> dict:
    idx, clusters = build_index(recs_cmp, model_field)
    return {"idx": idx, "clusters": clusters, "h1": h1(idx, included, models),
            "h2": h2(idx, clusters, pairs, included, b, seed), "h5": h5(idx, clusters, pairs, included, b, seed)}


def analyse(recs, runs, error_keys, pairs=PAIRS, candidates=CANDIDATES, included=None, compare_split: str = "test",
            model_field: str = "pin", b: int = C.BOOT_B, seed: int = C.BOOT_SEED, models=None, keep: str = "first",
            canary: dict | None = None, pins_path: str | None = DEFAULT_PINS, dropped_dirs=None,
            min_test: int = MIN_TEST) -> dict:
    matched = None
    if models:
        recs, matched = C.select_models(recs, models, model_field)
        if canary and canary.get("records"):
            canary = dict(canary, records=C.select_models(canary["records"], models, model_field)[0])
    recs = [r for r in recs if r.get("pack") in pairs]
    idx_all, _ = build_index(recs, model_field)
    recs_cmp = [dict(r, split="test") for r in recs if r.get("split") == compare_split]
    test_units = units_by(recs, "test" if compare_split == "test" else compare_split)
    elig = eligibility(idx_all, test_units, list(pairs), min_test=min_test)
    override = None
    if included is not None:
        override = [p for p in included]
        for e in elig:
            e["included_by_rule"] = e["included"]
            e["included"] = e["pair"] in override
            e["eligible"] = None if e["value"] is None else e["included"]
        inc = [p for p in pairs if p in override]
    else:
        inc = [e["pair"] for e in elig if e["included"]]
    panel = matched if matched else None
    main = compare(recs_cmp, inc, [p for p in pairs if p in candidates], b, seed, model_field, panel)
    idx, clusters = main["idx"], main["clusters"]
    dr = drift(canary, recs_cmp, pairs, model_field)
    sens = None
    if dr["flagged"]:
        kept = [r for r in recs_cmp if r.get(model_field) not in set(dr["flagged"])]
        left = [m for m in (panel or PANEL) if m not in set(dr["flagged"])]
        s = compare(kept, inc, [p for p in pairs if p in candidates], b, seed, model_field, left)
        sens = {"without": dr["flagged"], "h1": s["h1"], "h2": s["h2"]}
    descriptive = selection_vs_none(idx, [p for p in pairs if p not in inc])
    res = {"settings": {"pairs": list(pairs), "candidates": list(candidates), "compare_split": compare_split,
                        "model_field": model_field, "bootstrap_b": b, "bootstrap_seed": seed, "threshold": THRESHOLD,
                        "min_test": min_test, "alpha": C.ALPHA, "keep": keep, "models": matched,
                        "included_override": override},
           "runs": runs, "n_records": len(recs), "n_error_keys": len(error_keys), "error_keys": error_keys[:50],
           "no_metric": sum(metrics(r).get(METRIC) is None for r in recs),
           "coverage": coverage(recs_cmp), "drift": dr, "identity": identity_check(recs, pins_path),
           "eligibility": elig, "included": inc, "h1_status": C.h1_status(elig, main["h1"]["rows"]), "h1": main["h1"],
           "h2": main["h2"], "h5": main["h5"], "zero_shot": zero_shot(idx, [p for p in pairs if p in candidates]),
           "descriptive": descriptive, "sensitivity": sens, "cells": cell_table(recs_cmp),
           "strata": stratum_table(recs_cmp, idx), "reasons": reasons_table(recs_cmp),
           "b4": b4_report(recs_cmp, idx), "mozilla_groups": mozilla_groups(recs_cmp, idx),
           "dropped": dropped_counts(dropped_dirs)}
    return res


# ---------------------------------------------------------------------------------------------------------- report

def _t(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _p(x, d=1):
    return "n/a" if x is None else f"{100 * x:.{d}f}"


def _n(x, d=0):
    return "-" if x is None else f"{x:,.{d}f}"


def _g(x):
    return "-" if x is None else f"{x:.3g}"


def _ci(r):
    return f"[{r['ci_low_pp']:+.1f}, {r['ci_high_pp']:+.1f}]"


def render(res: dict) -> str:
    s = res["settings"]
    split = s["compare_split"]
    out = ["# Study 3 analysis (HYPOTHESES_v2_study3)", ""]
    if split != "test":
        out += [f"**Comparisons on the {split} split: a check of the procedure, not a result of the study.**", ""]
    out += [f"Pairs: {', '.join(s['pairs'])}. Comparisons on the {split} split, eligibility on dev. Unit = one task, mean "
            f"of core_ok_s3 over its rounds. Intervals: cluster bootstrap over source files, {s['bootstrap_b']} "
            f"resamples, seed {s['bootstrap_seed']}. Duplicate records of a key: the {s['keep']} by time stamp is used."
            + (f" Models: {', '.join(s['models'])}." if s.get("models") else ""), ""]

    out += ["## Records", ""]
    out += [_t(["run", "family", "model", "lines", "not JSON", "records", "with an error", "duplicates not used"],
               [[r["run"], r["family"], r["pin"] or r.get("backend"), r["lines"], r["corrupt"], r["records"], r["error_records"],
                 r["duplicates_not_used"]] for r in res["runs"]]), ""]
    out += [f"Records used: {res['n_records']}; keys with errors only (left out): {res['n_error_keys']}; records without "
            f"core_ok_s3: {res['no_metric']}.", ""]
    if res["coverage"]:
        out += ["Cells with fewer tasks than the largest cell of the pair (the run is not complete):", "",
                _t(["pair", "model", "condition", "tasks", "of"],
                   [[c["pack"], c["model"], c["condition"], c["tasks"], c["of"]] for c in res["coverage"]]), ""]

    out += _render_identity(res["identity"]) + _render_drift(res["drift"])

    out += ["## Eligibility for H1-S3 (Section 3.2: at least "
            f"{s['min_test']} test tasks and mean core_ok_s3 of none on dev, over the models, below {s['threshold']:.2f})", ""]
    if s.get("included_override") is not None:
        out += [f"**The pairs of H1-S3 were set with --included ({', '.join(s['included_override']) or 'none'}); the "
                "rule below is shown for information.**", ""]
    rows = []
    for e in res["eligibility"]:
        pm = ", ".join(f"{m}: {_p(e['per_model'][m])}" for m in pin_order(e["per_model"]))
        rows.append([e["pair"], e["test_tasks"], _p(e["value"]), e["n_models"], "yes" if e["included"] else "no",
                     "; ".join(e["reasons"]) or "-", pm])
    out += [_t(["pair", "test tasks", "none on dev (%)", "models", "in H1-S3", "why not", "per model (%)"], rows), ""]

    h = res["h1"]
    out += ["## H1-S3 (confirmatory): selection vs none, exact two-sided sign test, Holm over these tests", ""]
    if h["rows"]:
        out += [_t(["pair", "model", "tasks", "better", "worse", "tied", "mean diff (pp)", "p", "p (Holm)", "supports"],
                   [[r["pack"], r["model"], r["units"], r["up"], r["down"], r["tie"], f"{r['mean_diff_pp']:+.1f}",
                     _g(r["p"]), _g(r["p_holm"]), "yes" if r["supports"] else "no"] for r in h["rows"]]), "",
                f"Holm family: {h['expected_tests']} tests registered (included pairs x models), {h['tests']} with data, "
                f"a cell without data counts as p = 1; supports = adjusted p < "
                f"{s['alpha']} and a positive mean difference. Tests that support H1-S3: {h['supporting']} of "
                f"{h['tests']}. With a family of {h['expected_tests']} a test needs at least "
                f"{h['min_tasks_all_positive']} tasks with a non-zero difference, all positive.", ""]
        if h["missing_cells"]:
            out += ["Cells of the family without data: " + ", ".join(f"{p}/{m}" for p, m in h["missing_cells"]) + ".", ""]
    else:
        out += [{"not_testable": "H1-S3 is not testable: no pair meets Section 3.2. The other hypotheses are still run.",
                 "no_dev_data": "H1-S3 cannot be assessed: no pair has dev data for the eligibility rule.",
                 "no_test_data": "H1-S3: an included pair has no paired test tasks."}.get(res["h1_status"], "-"), ""]

    h = res["h2"]
    out += [f"## H2-S3: selection vs fulldoc and section (margin {h['margin_pp']:.0f} pp) and vs the retrieval "
            "conditions (secondary; all candidate pairs)", ""]
    for ref in ("fulldoc", "section"):
        out += [f"Against `{ref}`:", "",
                _t(["pair", "model", "tasks", "files", "mean diff (pp)", "95% CI (pp)", "verdict"],
                   [[r["pack"], r["model"], r["units"], r["clusters"], f"{r['mean_diff_pp']:+.1f}", _ci(r), r["verdict"]]
                    for r in h[ref]]), ""]
    out += [_t(["pair", "model", "condition", "tasks", "better", "worse", "tied", "mean diff (pp)", "p", "p (Holm)", "higher"],
               [[r["pack"], r["model"], r["baseline"], r["units"], r["up"], r["down"], r["tie"],
                 f"{r['mean_diff_pp']:+.1f}", _g(r["p"]), _g(r["p_holm"]), "yes" if r["higher"] else "no"]
                for r in h["retrieval"]]), "", f"Holm family: {len(h['retrieval'])} tests (chunk is TF-IDF).", ""]
    out += [_t(["pair", "model", "vs fulldoc", "vs section", "higher than chunk, bm25 and dense", "cell"],
               [[c["pack"], c["model"], c["fulldoc"], c["section"], "yes" if c["higher_than_all_retrieval"] else "no",
                 c["cell"]] for c in h["cells"]]), "",
            f"Summary over the candidate pairs: **{h['summary']}**; over the pairs included in H1-S3: "
            f"**{h['summary_included']}**.", ""]

    h = res["h5"]
    out += [f"## H5-S3 (exploratory): kind inferred from the code - kind from metadata, B4 and B5 (margin {h['margin_pp']:.0f} pp)", ""]
    if h["rows"]:
        out += [_t(["pair", "model", "tasks", "files", "mean diff (pp)", "95% CI (pp)", "cell"],
                   [[r["pack"], r["model"], r["units"], r["clusters"], f"{r['mean_diff_pp']:+.1f}", _ci(r), r["cell"]]
                    for r in h["rows"]]), "",
                f"Summary over the candidate pairs: **{h['summary']}**; over the included pairs: "
                f"**{h['summary_included']}**.", ""]
    else:
        out += ["No infer trials were given (the infer family is run apart from the meta family).", ""]

    z = res["zero_shot"]
    out += ["## Gain of selection against zero-shot compliance (exploratory, Spearman as in Study 1)", ""]
    zr = [["all candidate pairs", z["pooled"]["n_cells"], _g(z["pooled"]["rho"]), _g(z["pooled"]["p"]),
           z["pooled"]["method"]]]
    for pair, v in z["per_pair"].items():
        zr.append([pair, v["n_cells"], _g(v["rho"]), _g(v["p"]), v["method"]])
    out += [_t(["pairs", "cells (pair x model)", "rho", "p", "method"], zr), ""]

    if res["descriptive"]:
        out += ["## Pairs outside H1-S3: selection vs none (descriptive; p not adjusted)", "",
                _t(["pair", "model", "tasks", "none (%)", "selection (%)", "mean diff (pp)", "better", "worse", "tied", "p"],
                   [[r["pack"], r["model"], r["units"], _p(r["none"]), _p(r["selection"]), f"{r['mean_diff_pp']:+.1f}",
                     r["up"], r["down"], r["tie"], _g(r["p"])] for r in res["descriptive"]]), ""]

    sens = res.get("sensitivity")
    if sens:
        out += [f"## Sensitivity without the flagged models ({', '.join(sens['without'])})", "",
                _t(["pair", "model", "tasks", "mean diff (pp)", "p", "p (Holm)", "supports"],
                   [[r["pack"], r["model"], r["units"], f"{r['mean_diff_pp']:+.1f}", _g(r["p"]), _g(r["p_holm"]),
                     "yes" if r["supports"] else "no"] for r in sens["h1"]["rows"]]), "",
                f"H1-S3 Holm family without the flagged models: {sens['h1']['tests']} tests. H2-S3: "
                f"**{sens['h2']['summary']}** (included pairs: **{sens['h2']['summary_included']}**).", ""]

    out += ["## Tasks by pair and stratum", "",
            "The rules G1, O2 and J2 have fewer than 20 test tasks and are reported at the level of the pair only "
            "(Section 1.3). Values are the mean over the models of core_ok_s3 (mean over the tasks of the stratum).", "",
            _t(["pair", "stratum", "tasks", "none (%)", "selection (%)"],
               [[r["pack"], r["stratum"], r["tasks"], "pair level only" if r["pair_level_only"] else _p(r[NONE]),
                 "pair level only" if r["pair_level_only"] else _p(r[SELECTION])] for r in res["strata"]]), ""]

    b4 = res["b4"]
    if b4["exact"]:
        out += ["## H4-S3 (descriptive): B4 exact match with the developer's name, and B4 by origin of the rename", "",
                "Tasks by origin: " + ", ".join(f"{k} {v}" for k, v in b4["units_by_group"].items()) + ". "
                "exact = share of tasks (mean over the rounds); no test.", "",
                _t(["model", "condition", "tasks", "origin", "exact match (%)"],
                   [[e["model"], e["condition"], e["tasks"], e["group"], _p(e["exact_match"])] for e in b4["exact"]]), ""]
        if b4["origin"]:
            out += ["B4, selection vs none by origin of the rename:", "",
                    _t(["origin", "model", "tasks", "none (%)", "selection (%)", "mean diff (pp)", "better", "worse", "tied"],
                       [[r["group"], r["model"], r["units"], _p(r["none"]), _p(r["selection"]), f"{r['mean_diff_pp']:+.1f}",
                         r["up"], r["down"], r["tie"]] for r in b4["origin"]]), ""]
    mg = res["mozilla_groups"]
    if mg["rows"]:
        out += ["## Mozilla B5 by group of directories (sensitivity; " + ", ".join(mg["directories"]) + " against all others)",
                "", "Tasks: " + ", ".join(f"{k} {v}" for k, v in mg["groups"].items()) + ".", "",
                _t(["group", "model", "tasks", "none (%)", "selection (%)", "mean diff (pp)", "better", "worse", "tied", "p"],
                   [[r["group"], r["model"], r["units"], _p(r["none"]), _p(r["selection"]), f"{r['mean_diff_pp']:+.1f}",
                     r["up"], r["down"], r["tie"], _g(r["p"])] for r in mg["rows"]]), ""]

    out += ["## Results by condition (exploratory)", "",
            "core_ok_s3, parsed answers and exact_match (B4 only) in % (mean over tasks of the mean over rounds); retrieval "
            "= share of graph trials that brought back the rules of the task; tokens are means per trial; cost is the sum "
            "in USD; at limit = trials that ended at the output limit.", "",
            _t(["pair", "model", "condition", "tasks", "trials", "core_ok_s3", "parsed", "exact", "retrieval", "prompt tok",
                "completion tok", "cost", "at limit"],
               [[r["pack"], r["model"], r["condition"], r["tasks"], r["trials"], _p(r["core_ok_s3"]), _p(r["parsed"]),
                 _p(r["exact_match"]), _p(r["retrieval_hit"]), _n(r["prompt_tokens"]), _n(r["completion_tokens"]),
                 "-" if r["cost_usd"] is None else f"{r['cost_usd']:.4f}", r["at_limit"]] for r in res["cells"]]), ""]

    if res["reasons"]:
        out += ["## Why rewrite tasks failed (all models pooled; a trial can have several reasons)", "",
                _t(["pair", "condition", "trials", "returned unchanged", "reasons"],
                   [[r["pack"], r["condition"], r["trials"], r["unchanged"],
                     ", ".join(f"{k} {v}" for k, v in r["reasons"].items()) or "-"] for r in res["reasons"]]), ""]
    if res["dropped"]:
        out += ["## Candidates dropped by the builders, by reason code", "",
                _t(["pair", "source", "reason", "candidates"],
                   [[r["pack"], r["source"], r["reason"], r["candidates"]] for r in res["dropped"]]), ""]
    return "\n".join(out)


def _render_identity(idn: dict) -> list:
    out = ["## Checkpoint field of the responses against the pin", ""]
    if not idn["available"]:
        return out + ["The pin file could not be read.", ""]
    out += [_t(["model", "trials", "pinned checkpoint", "responses with another value", "values seen"],
               [[r["model"], r["trials"], r["expected"] or "none (not dated)", "-" if r["different"] is None else r["different"],
                 ", ".join(f"{k} ({v})" for k, v in r["response_models"].items())] for r in idn["models"]]), ""]
    return out


def _render_drift(dr: dict) -> list:
    out = ["## Drift check (HYPOTHESES_v2 Section 2.1: canary before and after, condition none)", ""]
    if not dr["available"]:
        return out + ["No canary run folders were given.", ""]
    out += [_t(["model", "units", "before (%)", "after (%)", "change (pp)", "pass->fail", "fail->pass", "McNemar p",
                "same output (%)", "model/provider/fingerprint", "flagged"],
               [[r["model"], r["units"], _p(r["before"]), _p(r["after"]),
                 "-" if r["before"] is None else f"{100 * (r['after'] - r['before']):+.1f}", r["down"], r["up"],
                 _g(r["mcnemar_p"]), _p(r["same_output"]), "changed" if r["identity_changed"] else "same",
                 "yes" if r["flagged"] else "no"] for r in dr["models"]]), ""]
    for r in dr["models"]:
        extra = []
        if r["before_only"] or r["after_only"]:
            extra.append(f"units in one canary run only: before {r['before_only']}, after {r['after_only']}")
        extra.append(f"first trial {' / '.join(r['first_identity'] or [])}; last trial {' / '.join(r['last_identity'] or [])}; "
                     f"distinct values {len(r['distinct_identities'])}")
        out += [f"- {r['model']}: " + "; ".join(extra) + "."]
    out += ["", "Flagged: changed model, provider or system_fingerprint between the first and the last trial of the model, "
            "or McNemar p < 0.05. A flag changes no data; see the sensitivity analysis.", ""]
    return out


def run(run_dirs, keep="first", canary_dirs=None, **kw) -> tuple:
    recs, runs, error_keys = read_runs(run_dirs, keep)
    res = analyse(recs, runs, error_keys, keep=keep, canary=read_canary(canary_dirs, keep), **kw)
    return res, render(res)


def dumps(res: dict) -> str:
    return json.dumps(res, indent=2, sort_keys=True, default=str)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dirs", nargs="+", help="run folders (each with a trials.jsonl and a config.json)")
    ap.add_argument("--canary", nargs="+", default=[], help="canary run folders (drift check)")
    ap.add_argument("--pairs", default=",".join(PAIRS))
    ap.add_argument("--included", default=None,
                    help="set the pairs of H1-S3 by hand (comma-separated, may be empty); default: the rule of Section 3.2")
    ap.add_argument("--models", default="", help="models to include (a name matches every model whose name contains it)")
    ap.add_argument("--model-field", default="pin")
    ap.add_argument("--keep", choices=["first", "last"], default="first")
    ap.add_argument("--compare-split", choices=["test", "dev"], default="test")
    ap.add_argument("--min-test", type=int, default=MIN_TEST)
    ap.add_argument("--pins", default=DEFAULT_PINS, help="models/model_pins_s3.json, for the checkpoint check")
    ap.add_argument("--dropped-dir", action="append", default=[],
                    help="a builder output folder with <pair>_dropped.tsv files (repeatable)")
    ap.add_argument("--bootstrap", type=int, default=C.BOOT_B)
    ap.add_argument("--seed", type=int, default=C.BOOT_SEED)
    ap.add_argument("--out", default=None, help="write the report (markdown) here")
    ap.add_argument("--json", default=None, help="write the full results (JSON) here")
    a = ap.parse_args(argv)
    missing = [d for d in a.run_dirs + a.canary if not os.path.exists(os.path.join(d, "trials.jsonl"))]
    if missing:
        print("no trials.jsonl in: " + ", ".join(missing), file=sys.stderr)
        return 2
    pairs = tuple(p.strip() for p in a.pairs.split(",") if p.strip())
    try:
        res, md = run(a.run_dirs, keep=a.keep, canary_dirs=a.canary, pairs=pairs,
                      included=None if a.included is None else [p.strip() for p in a.included.split(",") if p.strip()],
                      compare_split=a.compare_split, model_field=a.model_field, b=a.bootstrap, seed=a.seed,
                      models=[m.strip() for m in a.models.split(",") if m.strip()], pins_path=a.pins,
                      dropped_dirs=a.dropped_dir, min_test=a.min_test)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(md + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            f.write(dumps(res) + "\n")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
