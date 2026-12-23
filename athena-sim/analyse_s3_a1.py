#!/usr/bin/env python3
"""Results of Study 3 by the age of the code (addendum S3-A1). Reads the trials, the task list and the table written by
tools/age_of_code_s3.py; runs no model.

  python3 analyse_s3_a1.py runs/s3test_*_meta --out ../analysis/s3_a1.md --json ../analysis/s3_a1.json"""
import argparse, csv, json, os, sys
from collections import Counter

ap = argparse.ArgumentParser()
SIM = os.path.dirname(os.path.abspath(__file__))
ap.add_argument("--tasks", default=os.path.join(SIM, "..", "athena-corpus", "pins", "study3_tasks.tsv"))
ap.add_argument("--age", default=os.path.join(SIM, "..", "analysis", "s3_a1_age_of_code.tsv"))
for x in ("--out", "--json"):
    ap.add_argument(x, required=True)
ap.add_argument("--split", default="test")
ap.add_argument("runs", nargs="+")
a = ap.parse_args()
sys.path.insert(0, SIM)
import analyse_study3 as A

PAIRS = [p for p in A.PAIRS if p != "godot-b4"]
age = {(r["pair"], r["side"], int(r["rank"]), r["stratum"]): r for r in csv.DictReader(open(a.age, encoding="utf-8"), delimiter="\t")}
task_rows = list(csv.DictReader(open(a.tasks, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
recs, _, _ = A.read_runs(a.runs)
recs = [dict(r, split="test") for r in recs if r.get("pack") in PAIRS and r.get("split") == a.split]  # the index reads split "test"
idx, _ = A.build_index(recs, "pin")
groups, res, md = {}, {}, ["# Results by the age of the code (addendum S3-A1)", ""]
for p in PAIRS:
    tasks = [t for t in task_rows if t["pair"] == p and t["split"] == a.split]
    rows = [(t["task_id"], age[(p, t["split"], int(t["rank"]), t["stratum"])]) for t in tasks]
    assert all(r["unit_text_ok"] == "yes" for _, r in rows), p
    ids = {u for u, _ in rows}
    keys = {u for m in A.C.models_of(idx, p) for u in A.C._cell(idx, p, m, A.NONE)}
    assert keys == ids, (p, len(keys), len(ids), sorted(keys ^ ids)[:3])
    days = sorted(r["unit_day"] for _, r in rows)
    lines = sorted(r["line_day"] for _, r in rows)
    res[p] = {"tasks": len(rows), "unit": dict(Counter(r["unit_vs_cutoff"] for _, r in rows)),
              "line": dict(Counter(r["line_vs_cutoff"] for _, r in rows)),
              "line_day_quartiles": [lines[len(lines) * q // 4] for q in (1, 2, 3)],
              "unit_day_quartiles": [days[len(days) * q // 4] for q in (1, 2, 3)], "results": {}}
    for g in ("before", "after"):
        units = {u for u, r in rows if r["unit_vs_cutoff"] == g}
        res[p]["results"][g] = A.selection_vs_none(idx, [p], units) if units else []
md += ["| pair | test tasks | unit changed before / after the cutoff | line before / after | median day of the line | median day of the unit |", "|---|---|---|---|---|---|"]
for p, r in res.items():
    c = lambda k: "%d / %d" % (r[k].get("before", 0), r[k].get("after", 0))
    md.append("| %s | %d | %s | %s | %s | %s |" % (p, r["tasks"], c("unit"), c("line"), r["line_day_quartiles"][1], r["unit_day_quartiles"][1]))
md += ["", "| pair | model | group | tasks | none (%) | selection (%) | diff (pp) | note |", "|---|---|---|---|---|---|---|---|"]
for p, r in res.items():
    for g in ("before", "after"):
        for x in r["results"][g]:
            md.append("| %s | %s | %s | %d | %.1f | %.1f | %+.1f | %s |" % (p, x["model"], g, x["units"], 100 * x["none"], 100 * x["selection"], x["mean_diff_pp"], "small" if x["units"] < 10 else ""))
open(a.out, "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(res, open(a.json, "w", encoding="utf-8"), indent=1, sort_keys=True)
print("\n".join(md[:14]))
