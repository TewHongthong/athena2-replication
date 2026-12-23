#!/usr/bin/env python3
"""analyse_h3_s3 - the analysis of H3-S3, the behaviour check on Django (HYPOTHESES_v2_study3.md, Sections 3.3 and 5).

  python3 analyse_h3_s3.py RUN_DIR... --jobs h3_jobs.trials.jsonl --results h3_results.jsonl \
      [--tasks h3_tasks.json] [--selection b5.tsv b6.tsv] [--baseline h3_baseline.json] \
      [--controls ctrl_results.jsonl ...] [--notes notes.tsv] [--split test] [--out h3.md] [--json h3.json]

Inputs. The run folders of the meta family (the kind from metadata) with the trials of the Django pairs, and the output
of s3_h3_run.py that was run on the same trials (h3_jobs.trials.jsonl: which trials gave which output of which task;
h3_results.jsonl: what happened when the output was applied and the tests were run). A trial joins its result through
its key; the file of the trial is its cluster. With --selection the trials of the tasks that the check left out
(h3_tasks.json) are told apart from trials that have no job. Run folders of the infer family are not used. The file is
outside athena_s3/ and athena3.py, so it is not part of the code hash of the freeze; it reads results and runs no model
and no test.

What it computes (Section 3.3). The unit is the task: the mean over its rounds of "the output passes" (the result is
pass, or unchanged: the unit or the name is the same as before), paired with none on the same task. An output that
does not parse or cannot be applied fails; so does a timeout. A task whose tests had no baseline (no_baseline) is left
out of every comparison and counted. For each model, selection (condition graph) minus none over the tasks of both
Django pairs together, with a 95% cluster-bootstrap interval over source files (the resamples and the seed of Study 1);
H3-S3 is supported for the model when the lower limit is above -5 pp (a cell whose upper limit is below -5 pp is shown as
clearly against, as for H2-S3 and H5-S3). H3-S3 is not part of the Holm family of H1-S3. Descriptive: the same
difference pooled over the models (one record per model and task, the resampling by source file), and for each pair.
Also reported (Section 5): the tasks left out with the reason, the tests that must still pass, the outputs that were
run, the results of every kind, the behaviour of the outputs that pass or fail core_ok_s3, and the controls that use no
model output (unit unchanged, body replaced by a raise, name plus a suffix, only the definition renamed) with the tasks
that failed and why (--notes: a tab-separated file with the columns task, key, reason; the key is a control name, or
left_out for a task that was left out).

A result of tool_error is a defect of the tool, never a result: the file stops with an error. Standard library only (and
the statistics of Studies 1 and 2 through analyse_study3 and athena).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import statistics
import sys
from collections import Counter, defaultdict

SIM = os.path.dirname(os.path.abspath(__file__))
if SIM not in sys.path:
    sys.path.insert(0, SIM)

import analyse_study3 as A  # noqa: E402
from athena import confirmatory as C  # noqa: E402
from athena import secondary as S  # noqa: E402
from athena.report import mean  # noqa: E402

DJANGO = ("django-b5", "django-b6")
BOTH = "django"                      # the two Django pairs together (the registered unit of the verdict)
ALL_MODELS = "django [all models]"   # pooled over the models (descriptive)
POOLED = "all models"
CONDS = (A.NONE, A.SELECTION)
MARGIN = 0.05                        # Section 3.3: the lower limit must be above -5 pp
PASS = ("pass", "unchanged")
FAIL = ("fail", "apply_error", "no_parse", "timeout")
RESULTS = ("pass", "unchanged", "fail", "apply_error", "no_parse", "timeout")
KNOWN = PASS + FAIL + ("no_baseline", "tool_error")
EXPECT = {"identity": "pass", "rename_suffix": "pass", "break_body": "fail"}   # def_only has no expected result
LEFT_OUT = "left_out"


# ---------------------------------------------------------------------------------------------------------- inputs

def read_jsonl(paths) -> list:
    out = []
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError as e:
                    raise ValueError(f"{p}, line {n}: not JSON ({e.msg})")
                if not isinstance(d, dict):
                    raise ValueError(f"{p}, line {n}: not an object")
                out.append(d)
    return out


def read_jobs(paths) -> dict:
    """trial key -> (task, output key). A trial that two jobs claim is an error."""
    out: dict = {}
    for d in read_jsonl(paths):
        for tk in d.get("trials") or []:
            job = (d["task"], d["key"])
            if out.setdefault(tk, job) != job:
                raise ValueError(f"trial {tk} is in two jobs: {out[tk]} and {job}")
    return out


def read_results(paths) -> dict:
    """(task, output key) -> record; a repeated line replaces the earlier one."""
    out: dict = {}
    for d in read_jsonl(paths):
        res = d.get("result")
        if res not in KNOWN:
            raise ValueError(f"result {res!r} of {d.get('task')} {d.get('key')} is not a known result")
        out[(d["task"], d["key"])] = d
    bad = sorted(k for k, v in out.items() if v["result"] == "tool_error")
    if bad:
        raise ValueError(f"{len(bad)} results are tool_error (a defect of the tool, never a result), for example "
                         f"{bad[0][0]} {bad[0][1]}: {out[bad[0]].get('detail', '')}")
    return out


def read_tasks(paths) -> dict:
    """{"eligible": n, "left_out": {task: reason}, "time_cap": cap} from the h3_tasks.json files (summed)."""
    eligible, left, cap = 0, {}, None
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        eligible += int(d.get("eligible") or 0)
        left.update(d.get("left_out") or {})
        cap = d.get("time_cap", cap)
    return {"eligible": eligible, "left_out": left, "time_cap": cap}


def read_selection(paths) -> tuple:
    """(by_unit, rows): by_unit[(pair, unit_sha256)] = task id; rows[task id] = the row of the selection table."""
    by_unit, rows = {}, {}
    for p in paths:
        with open(p, "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                tid = f"{r['pair']}:{r['side']}:{r['rank']}"
                rows[tid] = r
                by_unit[(r["pair"], r["unit_sha256"])] = tid
    return by_unit, rows


def read_baselines(paths) -> dict:
    out: dict = {}
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            out.update(json.load(f))
    return out


def read_notes(path) -> dict:
    """(task, key) -> reason."""
    out: dict = {}
    if not path:
        return out
    with open(path, "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            out[(r["task"], r["key"])] = r["reason"]
    return out


# ----------------------------------------------------------------------------------------------------------- trials

def collect(recs, trial_job, results, by_unit, left_out, split: str = "test") -> list:
    """One row per trial of condition none or graph (meta family) of a Django pair on `split`, with its status:
    ok (the output was applied and has a result), no_baseline (the task had no test that passed before), left_out (the
    check left the task out), no_job (no job has this trial), no_result (the job has no result yet)."""
    rows = []
    for r in recs:
        if r.get("family") != "meta" or r.get("pack") not in DJANGO or r.get("condition") not in CONDS \
                or r.get("split") != split:
            continue
        job = trial_job.get(r["key"])
        tid = job[0] if job else by_unit.get((r.get("pair") or r.get("pack"), r.get("unit_sha256")))
        row = {"trial": r["key"], "task": tid, "pair": r["pack"], "model": r.get("pin"), "condition": r["condition"],
               "cluster": A.cluster_of(r), "core_ok": A.metrics(r).get(A.METRIC), "job": job[1] if job else None,
               "result": None, "passed": None, "status": None}
        if job is None:
            row["status"] = "left_out" if tid in left_out else "no_job"
            row["reason"] = left_out.get(tid)
        else:
            res = results.get(job)
            if res is None:
                row["status"] = "no_result"
            elif res["result"] == "no_baseline":
                row["status"], row["result"] = "no_baseline", "no_baseline"
            else:
                row["status"], row["result"] = "ok", res["result"]
                row["passed"] = res["result"] in PASS
        rows.append(row)
    return rows


def completeness(rows) -> list:
    by: dict = defaultdict(Counter)
    for r in rows:
        by[r["model"]][r["status"]] += 1
        by[r["model"]]["trials"] += 1
    return [dict(model=m, **{k: by[m][k] for k in ("trials", "ok", "no_baseline", "left_out", "no_job", "no_result")})
            for m in A.pin_order(by)]


def build_index(rows, split: str) -> tuple:
    """idx[(split, pack, model, condition)][unit] = [0/1 per round]; the packs are the two pairs, BOTH (the two pairs
    together) and ALL_MODELS (one record per model and task, model label POOLED); the cluster is the source file."""
    idx: dict = defaultdict(lambda: defaultdict(list))
    clusters: dict = {}
    for r in rows:
        if r["status"] != "ok":
            continue
        v = 1.0 if r["passed"] else 0.0
        for pack, model, unit in ((r["pair"], r["model"], r["task"]), (BOTH, r["model"], r["task"]),
                                  (ALL_MODELS, POOLED, f"{r['model']}|{r['task']}")):
            idx[(split, pack, model, r["condition"])][unit].append(v)
            clusters[(pack, unit)] = r["cluster"]
    return idx, clusters


def rates(idx, pack, model, split) -> tuple:
    units, _d, _u, _w, _t = C.paired(C._cell(idx, pack, model, A.SELECTION, split), C._cell(idx, pack, model, A.NONE, split))
    nm = C.unit_means(C._cell(idx, pack, model, A.NONE, split))
    sm = C.unit_means(C._cell(idx, pack, model, A.SELECTION, split))
    return mean([nm[u] for u in units]), mean([sm[u] for u in units])


def contrasts(idx, clusters, packs, split, b, seed) -> list:
    rows = S.contrast(idx, idx, clusters, packs, A.SELECTION, A.NONE, split=split, b=b, seed=seed)
    for r in rows:
        r["none"], r["selection"] = rates(idx, r["pack"], r["model"], split)
        r["verdict"] = S.verdict_noninferior(r["ci_low_pp"] / 100, r["ci_high_pp"] / 100, MARGIN)
        r["cell"] = A.VERDICT.get(r["verdict"], r["verdict"])
    return rows


def result_table(rows) -> list:
    by: dict = defaultdict(lambda: {"trials": 0, "jobs": set(), "n": Counter()})
    for r in rows:
        if r["status"] != "ok":
            continue
        e = by[(r["model"], r["condition"])]
        e["trials"] += 1
        e["jobs"].add((r["task"], r["job"]))
        e["n"][r["result"]] += 1
    out = []
    for (m, c) in sorted(by, key=lambda k: (A.PANEL.index(k[0]) if k[0] in A.PANEL else 99, str(k[0]), A.cond_rank(k[1]))):
        e = by[(m, c)]
        out.append({"model": m, "condition": c, "trials": e["trials"], "outputs_run": len(e["jobs"]),
                    **{k: e["n"][k] for k in RESULTS}})
    return out


def core_table(rows) -> list:
    """Behaviour of the outputs by core_ok_s3, pooled over the models (descriptive)."""
    by: dict = defaultdict(lambda: [0, 0])
    for r in rows:
        if r["status"] != "ok":
            continue
        k = (r["condition"], "no metric" if r["core_ok"] is None else ("core_ok_s3" if r["core_ok"] else "not core_ok_s3"))
        by[k][0] += 1
        by[k][1] += bool(r["passed"])
    return [{"condition": c, "core": g, "trials": n, "passed": p} for (c, g), (n, p) in
            sorted(by.items(), key=lambda kv: (A.cond_rank(kv[0][0]), kv[0][1]))]


def failures(rows, results, limit: int = 15) -> list:
    """The tasks whose outputs failed most often (trials), with the first failing tests of one failed output."""
    by: dict = defaultdict(lambda: {"trials": 0, "results": Counter(), "models": set(), "job": None})
    for r in rows:
        if r["status"] == "ok" and not r["passed"]:
            e = by[(r["task"], r["condition"])]
            e["trials"] += 1
            e["results"][r["result"]] += 1
            e["models"].add(r["model"])
            e["job"] = e["job"] or r["job"]
    out = []
    for (t, c), e in sorted(by.items(), key=lambda kv: (-kv[1]["trials"], kv[0]))[:limit]:
        rec = results.get((t, e["job"])) or {}
        out.append({"task": t, "condition": c, "trials": e["trials"], "models": len(e["models"]),
                    "results": dict(e["results"]), "failing": [x.get("test") for x in rec.get("failing") or []],
                    "detail": rec.get("detail")})
    return out


def tasks_report(tasks, selection_rows, baselines, notes) -> dict | None:
    if tasks is None:
        return None
    left = tasks["left_out"]
    by = Counter(left.values())
    kinds = Counter(notes.get((t, LEFT_OUT)) or "-" for t, r in left.items() if r == "no_covering_test")
    per = None
    if selection_rows:
        per_d: dict = defaultdict(lambda: {"tasks": 0, "left_out": Counter()})
        for tid, r in selection_rows.items():
            e = per_d[(r["pair"], r["side"])]
            e["tasks"] += 1
            if tid in left:
                e["left_out"][left[tid]] += 1
        per = [{"pair": p, "side": s, "tasks": e["tasks"], "left_out": dict(e["left_out"]),
                "eligible": e["tasks"] - sum(e["left_out"].values())} for (p, s), e in sorted(per_d.items())]
    base = None
    if baselines:
        n = [len(v) for v in baselines.values() if v]
        base = {"tasks": len(baselines), "without": sum(1 for v in baselines.values() if not v),
                "tests": sum(n), "median": statistics.median(n) if n else None, "max": max(n) if n else None}
    return {"eligible": tasks["eligible"], "left_out": len(left), "time_cap": tasks["time_cap"], "by_reason": dict(by),
            "no_covering_test_by_kind": dict(kinds), "per_pair": per, "baseline": base}


def controls_report(paths, notes) -> dict | None:
    if not paths:
        return None
    res = read_results(paths)
    by: dict = defaultdict(list)
    for (t, k), d in res.items():
        by[k].append(d)
    keys, unexpected = [], []
    for k in sorted(by):
        ds = sorted(by[k], key=lambda d: d["task"])
        c = Counter(d["result"] for d in ds)
        want = EXPECT.get(k)
        bad = [] if want is None else [d for d in ds if (d["result"] in PASS) != (want == "pass")]
        keys.append({"key": k, "tasks": len(ds), "expected": want or "-", **{x: c[x] for x in RESULTS},
                     "no_baseline": c["no_baseline"], "unexpected": len(bad)})
        for d in bad:
            unexpected.append({"task": d["task"], "key": k, "result": d["result"],
                               "failing": [x.get("test") for x in d.get("failing") or []], "detail": d.get("detail"),
                               "note": notes.get((d["task"], k))})
    return {"keys": keys, "unexpected": unexpected}


# --------------------------------------------------------------------------------------------------------- analysis

def analyse(recs, results, trial_job, tasks=None, by_unit=None, selection_rows=None, baselines=None, controls=None,
            notes=None, split: str = "test", b: int = C.BOOT_B, seed: int = C.BOOT_SEED) -> dict:
    notes = notes or {}
    left_out = (tasks or {}).get("left_out", {})
    rows = collect(recs, trial_job, results, by_unit or {}, left_out, split)
    idx, clusters = build_index(rows, split)
    models = sorted({r["model"] for r in rows}, key=lambda m: (A.PANEL.index(m) if m in A.PANEL else 99, str(m)))
    main = contrasts(idx, clusters, [BOTH], split, b, seed)
    main.sort(key=lambda r: (A.PANEL.index(r["model"]) if r["model"] in A.PANEL else 99, str(r["model"])))
    pooled = contrasts(idx, clusters, [ALL_MODELS], split, b, seed)
    by_pair = contrasts(idx, clusters, list(DJANGO), split, b, seed)
    by_pair.sort(key=lambda r: (A.pair_rank(r["pack"]), A.PANEL.index(r["model"]) if r["model"] in A.PANEL else 99))
    cells = [r["cell"] for r in main]
    ok = [r for r in rows if r["status"] == "ok"]
    left_tasks = {r["task"] for r in rows if r["status"] == "left_out"}
    nb_tasks = {r["task"] for r in rows if r["status"] == "no_baseline"}
    res = {"settings": {"split": split, "margin_pp": 100 * MARGIN, "bootstrap_b": b, "bootstrap_seed": seed,
                        "models": [m for m in models]},
           "completeness": completeness(rows), "n_trials": len(rows), "n_ok": len(ok),
           "complete": all(r["status"] in ("ok", "no_baseline", "left_out") for r in rows),
           "tasks_left_out_in_trials": len(left_tasks), "tasks_no_baseline": len(nb_tasks),
           "tasks": tasks_report(tasks, selection_rows, baselines, notes), "h3": main,
           "supported": sum(c == "supported" for c in cells), "n_models": len(main), "summary": A.summarise(cells),
           "pooled": pooled, "by_pair": by_pair, "results": result_table(rows), "core": core_table(rows),
           "failures": failures(rows, results), "controls": controls_report(controls, notes),
           "per_task": per_task(rows, results, baselines or {})}
    return res


def per_task(rows, results, baselines) -> list:
    """For the evidence kept (Section 5): per task, the outputs that were run, their results and the tests that had to
    pass. One record per task."""
    by: dict = defaultdict(lambda: {"outputs": {}, "trials": 0})
    for r in rows:
        if r["status"] != "ok":
            continue
        e = by[r["task"]]
        e["trials"] += 1
        e["outputs"][r["job"]] = r["result"]
    return [{"task": t, "trials": e["trials"], "outputs_run": len(e["outputs"]), "results": dict(Counter(e["outputs"].values())),
             "tests_that_must_pass": len(baselines.get(t) or []) if baselines else None} for t, e in sorted(by.items())]


# ---------------------------------------------------------------------------------------------------------- report

def _pp(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def render(res: dict) -> str:
    s = res["settings"]
    out = ["# H3-S3: the behaviour check on Django (HYPOTHESES_v2_study3 Section 3.3)", ""]
    if s["split"] != "test":
        out += [f"**Comparisons on the {s['split']} split: a check of the procedure, not a result of the study.**", ""]
    out += [f"Unit = one task, the mean over its rounds of 'the output passes the tests that passed before' (result pass or "
            f"unchanged), paired with none on the same task. Intervals: cluster bootstrap over source files, "
            f"{s['bootstrap_b']} resamples, seed {s['bootstrap_seed']}. Margin {s['margin_pp']:.0f} pp. Split: {s['split']}.", ""]

    if res["n_trials"]:
        out += ["## Trials and their results", "",
                A._t(["model", "trials", "with a result", "no baseline", "task left out", "no job", "no result yet"],
                     [[r["model"], r["trials"], r["ok"], r["no_baseline"], r["left_out"], r["no_job"], r["no_result"]]
                      for r in res["completeness"]]), ""]
        if not res["complete"]:
            out += ["**Not complete: some trials have no job or no result. Run s3_h3_run.py again on these trials before the "
                    "numbers below are used.**", ""]
        if res["tasks_no_baseline"]:
            out += [f"{res['tasks_no_baseline']} tasks had no test that passed before the change (no_baseline); they are left "
                    "out of every comparison. This reason is not one of those named in Section 3.3 (no covering test, "
                    "over the time cap).", ""]
    t = res["tasks"]
    if t:
        out += ["## Tasks left out of the check (Section 3.3)", "",
                f"Eligible tasks: {t['eligible']}; left out: {t['left_out']} "
                f"(time cap {t['time_cap']} s): " + (", ".join(f"{k} {v}" for k, v in sorted(t["by_reason"].items())) or "none") + ".", ""]
        if any(k != "-" for k in t["no_covering_test_by_kind"]):
            out += ["No covering test, by kind (from --notes): " +
                    ", ".join(f"{k} {v}" for k, v in sorted(t["no_covering_test_by_kind"].items())) + ".", ""]
        if t["per_pair"]:
            out += [A._t(["pair", "part", "tasks", "eligible", "left out"],
                         [[r["pair"], r["side"], r["tasks"], r["eligible"],
                           ", ".join(f"{k} {v}" for k, v in sorted(r["left_out"].items())) or "-"] for r in t["per_pair"]]), ""]
        b = t["baseline"]
        if b:
            out += [f"Tests that had to pass (passed in both runs before the change): {b['tests']} over {b['tasks'] - b['without']} "
                    f"tasks, median {b['median']} per task, largest {b['max']}; tasks without such a test: {b['without']}.", ""]

    if res["h3"]:
        out += ["## H3-S3: selection - none, per model, both Django pairs together", "",
                A._t(["model", "tasks", "files", "none (%)", "selection (%)", "diff (pp)", "95% CI (pp)", "better", "worse",
                      "tied", "cell"],
                     [[r["model"], r["units"], r["clusters"], _pp(r["none"]), _pp(r["selection"]), f"{r['mean_diff_pp']:+.1f}",
                       A._ci(r), r["up"], r["down"], r["tie"], r["cell"]] for r in res["h3"]]), "",
                f"Supported for a model when the lower limit is above -{s['margin_pp']:.0f} pp; clearly against when the upper "
                f"limit is below it. Models supported: {res['supported']} of {res['n_models']} with data. Summary: "
                f"{res['summary']}. The full interval is given so that a reader can compare it with another margin.", ""]
        if res["pooled"]:
            r = res["pooled"][0]
            out += ["### Pooled over the models (descriptive)", "",
                    f"{r['units']} model-task records in {r['clusters']} files: none {_pp(r['none'])}%, selection "
                    f"{_pp(r['selection'])}%, difference {r['mean_diff_pp']:+.1f} pp, 95% CI {A._ci(r)} pp.", ""]
        out += ["### By pair (descriptive)", "",
                A._t(["pair", "model", "tasks", "files", "none (%)", "selection (%)", "diff (pp)", "95% CI (pp)", "better",
                      "worse", "tied"],
                     [[r["pack"], r["model"], r["units"], r["clusters"], _pp(r["none"]), _pp(r["selection"]),
                       f"{r['mean_diff_pp']:+.1f}", A._ci(r), r["up"], r["down"], r["tie"]] for r in res["by_pair"]]), ""]
    elif res["n_trials"]:
        out += ["## H3-S3", "", "No model has trials of both conditions with a result.", ""]

    if res["results"]:
        out += ["## Results of the outputs that were applied (trials)", "",
                A._t(["model", "condition", "trials", "outputs run", *RESULTS],
                     [[r["model"], r["condition"], r["trials"], r["outputs_run"], *[r[k] for k in RESULTS]] for r in res["results"]]),
                "", "unchanged: the unit or the name is the same as before; it counts as a pass. no_parse: the output was not "
                "parsed in the trial. apply_error: the rename or the file does not parse.", ""]
        out += ["## Behaviour of the outputs by core_ok_s3, pooled over the models (descriptive)", "",
                A._t(["condition", "core_ok_s3", "trials", "passed", "passed (%)"],
                     [[r["condition"], r["core"], r["trials"], r["passed"], _pp(r["passed"] / r["trials"])] for r in res["core"]]), ""]
    if res["failures"]:
        out += ["## Tasks whose outputs failed most often", "",
                A._t(["task", "condition", "failed trials", "models", "results", "first failing tests of one output"],
                     [[f["task"], f["condition"], f["trials"], f["models"],
                       ", ".join(f"{k} {v}" for k, v in sorted(f["results"].items())),
                       "; ".join(x for x in f["failing"] if x)[:160] or (f["detail"] or "-")[:160]] for f in res["failures"]]), ""]

    c = res["controls"]
    if c:
        out += ["## Controls that use no model output", "",
                A._t(["control", "tasks", "expected", *RESULTS, "not as expected"],
                     [[r["key"], r["tasks"], r["expected"], *[r[k] for k in RESULTS], r["unexpected"]] for r in c["keys"]]), "",
                "identity (unit unchanged, run anyway) and rename_suffix (new name = old name + a suffix) should pass; "
                "break_body (body replaced by a raise) should fail; def_only (only the definition renamed) has no expected "
                "result: it fails where the uses are run and passes where no test reaches a use.", ""]
        if c["unexpected"]:
            out += [A._t(["task", "control", "result", "first failing tests or detail", "why (--notes)"],
                         [[u["task"], u["key"], u["result"], ("; ".join(x for x in u["failing"] if x) or u["detail"] or "-")[:140],
                           u["note"] or "-"] for u in c["unexpected"]]), ""]
    return "\n".join(out)


def run(run_dirs, jobs, results, keep="first", tasks=None, selection=None, baseline=None, controls=None, notes=None, **kw):
    recs, runs = [], []
    if run_dirs:
        recs, runs, _errors = A.read_runs(run_dirs, keep)
    by_unit, sel_rows = read_selection(selection) if selection else ({}, {})
    res = analyse(recs, read_results(results) if results else {}, read_jobs(jobs) if jobs else {},
                  tasks=read_tasks(tasks) if tasks else None, by_unit=by_unit, selection_rows=sel_rows,
                  baselines=read_baselines(baseline) if baseline else None, controls=controls, notes=read_notes(notes), **kw)
    res["runs"] = runs
    return res, render(res)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dirs", nargs="*", help="run folders of the meta family (each with a trials.jsonl and a config.json)")
    ap.add_argument("--jobs", nargs="*", default=[], help="h3_jobs.trials.jsonl of s3_h3_run.py")
    ap.add_argument("--results", nargs="*", default=[], help="h3_results.jsonl of s3_h3_run.py")
    ap.add_argument("--tasks", nargs="*", default=[], help="h3_tasks.json of s3_h3_run.py")
    ap.add_argument("--selection", nargs="*", default=[], help="the selection tables (django-b5 and django-b6)")
    ap.add_argument("--baseline", nargs="*", default=[], help="h3_baseline.json of s3_h3_run.py")
    ap.add_argument("--controls", nargs="*", default=[], help="h3_results.jsonl of the control runs")
    ap.add_argument("--notes", default=None, help="tab-separated: task, key, reason (why a control task failed; kind of a left-out task)")
    ap.add_argument("--split", choices=["test", "dev"], default="test")
    ap.add_argument("--keep", choices=["first", "last"], default="first")
    ap.add_argument("--bootstrap", type=int, default=C.BOOT_B)
    ap.add_argument("--seed", type=int, default=C.BOOT_SEED)
    ap.add_argument("--out", default=None, help="write the report (markdown) here")
    ap.add_argument("--json", default=None, help="write the full results (JSON) here")
    a = ap.parse_args(argv)
    if not a.run_dirs and not a.controls:
        print("give run folders (with --jobs and --results) or --controls", file=sys.stderr)
        return 2
    if a.run_dirs and not (a.jobs and a.results):
        print("run folders need --jobs and --results", file=sys.stderr)
        return 2
    missing = [d for d in a.run_dirs if not os.path.exists(os.path.join(d, "trials.jsonl"))]
    if missing:
        print("no trials.jsonl in: " + ", ".join(missing), file=sys.stderr)
        return 2
    try:
        res, md = run(a.run_dirs, a.jobs, a.results, keep=a.keep, tasks=a.tasks, selection=a.selection,
                      baseline=a.baseline, controls=a.controls, notes=a.notes, split=a.split, b=a.bootstrap, seed=a.seed)
    except (ValueError, OSError, KeyError) as e:
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(md + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            f.write(json.dumps(res, indent=2, sort_keys=True, default=str) + "\n")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
