"""The report of a Study 3 run: trials.csv and summary.md from the trials.jsonl of one or several run folders.

One table per (pack, condition): the number of trials, the share of answers that parsed, core_ok_s3 with its 95% Wilson
interval, the reasons of the failed rewrite tasks, the share of runs in which the graph condition brought back the rules
of the task, tokens and cost. With --baseline, a paired comparison of core_ok_s3 of every other condition with the
baseline over the tasks that both ran (exact McNemar test, Holm adjustment). The Study 1 report (athena.report) is used
for loading, the Wilson interval, the test and the CSV; it knows only rename and comment tasks, so it is not used for the
tables.
"""
from __future__ import annotations

import csv
import json
import os
from collections import Counter, defaultdict

from athena import report as R1

COND_ORDER = ["none", "fulldoc", "section", "chunk", "bm25", "dense", "graph"]


def _cond_key(c):
    base = c.split("[", 1)[0]
    return (COND_ORDER.index(base) if base in COND_ORDER else 99, c)


def _ok(r):
    return bool((r.get("metrics") or {}).get("core_ok_s3"))


def _row(rs):
    n = len(rs)
    m = [r["metrics"] for r in rs]
    hits = [(r.get("retrieval") or {}).get("core_hit", (r.get("retrieval") or {}).get("hit")) for r in rs]
    hits = [h for h in hits if h is not None]
    return [n, R1.pct(sum(x["parse_ok"] for x in m), n), R1.pct(sum(_ok(r) for r in rs), n, True),
            R1.pct(sum(hits), len(hits)) if hits else "-",
            R1.fmt(R1.mean([r.get("latency_s") for r in rs]), 2),
            f"{sum(r.get('prompt_tokens') or 0 for r in rs)}/{sum(r.get('completion_tokens') or 0 for r in rs)}",
            f"{sum(r.get('cost_usd') or 0 for r in rs):.4f}" if any(r.get("cost_usd") for r in rs) else "-"]


HEAD = ["n", "parsed", "core_ok_s3 [95% CI]", "rules retrieved", "latency s", "tokens in/out", "cost USD"]


def summarize(recs: list, errors: list, baseline: str | None = None, notes: list | None = None) -> str:
    if not recs:
        return "# Athena Sim Study 3 summary\n\nNo successful trials yet.\n"
    out = ["# Athena Sim Study 3 summary", ""]
    out.append(f"{len(recs)} successful trials, {len(errors)} trial keys with only errors. Rates are per trial; repeats "
               "of the same task are pooled (treat CIs and p-values as exploratory). core_ok_s3 is the metric of "
               "HYPOTHESES_v2_study3: naming tasks, the proposed name passes every core naming rule of its kind; "
               "rewrite tasks, the rewritten unit parses, the rule is gone, no new violation, the signature is kept.")
    for n in notes or []:
        out += ["", n]
    by = defaultdict(list)
    for r in recs:
        by[(r.get("pack"), r.get("backend"))].append(r)
    for (pack, backend), rs in sorted(by.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
        split = ",".join(sorted({r.get("split", "?") for r in rs}))
        out += ["", f"## {pack} - {backend} - split {split}", ""]
        groups = defaultdict(list)
        for r in rs:
            groups[r["condition"]].append(r)
        conds = sorted(groups, key=_cond_key)
        out.append(R1._table(["condition"] + HEAD, [[c] + _row(groups[c]) for c in conds]))
        if rs[0].get("task") == "rewrite":
            out += ["", "Reasons that a rewrite failed (a trial can have several):", ""]
            rows = []
            for c in conds:
                cnt = Counter(x.split(":")[0] if x.startswith("new_violation") else x
                              for r in groups[c] for x in (r["metrics"].get("reasons") or []))
                rows.append([c] + [cnt.get(k, 0) for k in ("no_code", "parse_error", "rule_remains", "signature_changed",
                                                           "new_violation", "empty_message", "new_naming_violation",
                                                           "original_not_a_function_unit")])
            out.append(R1._table(["condition", "no code", "parse error", "rule remains", "signature changed",
                                  "new violation", "empty message", "new naming violation", "original not a unit"], rows))
            unchanged = {c: sum(1 for r in groups[c] if r["metrics"].get("unchanged")) for c in conds}
            out += ["", "Answers that returned the code unchanged: " + ", ".join(f"{c} {k}" for c, k in unchanged.items())]
        strata = defaultdict(list)
        for r in rs:
            strata[r.get("stratum") or r.get("kind")].append(r)
        if len(strata) > 1:
            out += ["", "core_ok_s3 by stratum (all conditions pooled):", ""]
            out.append(R1._table(["stratum", "n", "core_ok_s3 [95% CI]"],
                                 [[s, len(v), R1.pct(sum(_ok(r) for r in v), len(v), True)] for s, v in sorted(strata.items())]))
        if baseline and baseline in groups:
            base = {r["unit_id"]: _ok(r) for r in groups[baseline]}
            rows, ps = [], []
            for c in conds:
                if c == baseline:
                    continue
                b = c_ = 0
                for r in groups[c]:
                    if r["unit_id"] in base:
                        a, o = base[r["unit_id"]], _ok(r)
                        b += (o and not a)
                        c_ += (a and not o)
                rows.append([c, b, c_]); ps.append(R1.mcnemar_p(b, c_))
            if rows:
                adj = R1.holm(ps)
                out += ["", f"Paired against `{baseline}` (b = ok here only, c = ok in the baseline only):", ""]
                out.append(R1._table(["condition", "b", "c", "p", "p (Holm)"],
                                     [r + [f"{p:.4f}", f"{a:.4f}"] for r, p, a in zip(rows, ps, adj)]))
    if errors:
        out += ["", f"Trial keys with errors only: {len(errors)} (first: {errors[0]})"]
    return "\n".join(out) + "\n"


def write_reports(run_dirs, out_dir: str | None = None, baseline: str | None = None) -> str:
    if isinstance(run_dirs, str):
        run_dirs = [run_dirs]
    out_dir = out_dir or run_dirs[0]
    os.makedirs(out_dir, exist_ok=True)
    recs, errors = R1.load_trials(run_dirs, label_variants=True)
    rows = []
    for r in sorted(recs, key=lambda r: r["key"]):
        row = R1._flat(r)
        for k in ("pair", "benchmark", "stratum", "rule", "construct_kind", "unit_scope", "unit_sha256", "provider"):
            if k in r:
                row[k] = r[k]
        rows.append(row)
    if rows:
        cols = []
        for r in rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(os.path.join(out_dir, "trials.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    notes = []
    for d in run_dirs:
        cp = os.path.join(d, "config.json")
        if os.path.exists(cp):
            try:
                with open(cp, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            except (OSError, json.JSONDecodeError):
                continue
            fz = cfg.get("frozen")
            if fz:
                notes.append(f"Run `{cfg.get('run_id')}` ({cfg.get('split')} split) was started from freeze "
                             f"`{fz.get('file')}` (sha256 {str(fz.get('sha256'))[:12]})"
                             + (" - **this is a RERUN of the test split**" if fz.get("rerun") else "") + ".")
    md = summarize(recs, errors, baseline, notes)
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write(md)
    return md
