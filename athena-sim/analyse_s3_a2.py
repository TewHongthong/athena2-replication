#!/usr/bin/env python3
"""Kinds of failure in the tests of Django B6 (addendum S3-A2). Runs no model and no test.

  python3 analyse_s3_a2.py --bench BENCH --runs RUNS --h3 ../s3_h3/test_confirmed --out ../analysis/s3_a2.md \
      --json ../analysis/s3_a2.json [--read 10]

BENCH is the folder of the task lists and RUNS the folder of the run folders as the harness wrote them. Both hold code of
Django and are not distributed; the records written by tools/strip_trials_s3.py are not enough for this script. --read
prints the first outputs with their code."""
import argparse, glob, json, os, re
from collections import Counter, defaultdict
ap = argparse.ArgumentParser()
ap.add_argument("--bench", required=True); ap.add_argument("--runs", required=True); ap.add_argument("--h3", required=True)
ap.add_argument("--out", required=True); ap.add_argument("--json", required=True); ap.add_argument("--read", type=int, default=0)
a = ap.parse_args()
lines = lambda p: [json.loads(x) for x in open(p, encoding="utf-8")]
task = {t["task_id"]: t for t in lines(os.path.join(a.bench, "django-b6", "tasks.jsonl")) if t["split"] == "test"}
trial = {}
for d in glob.glob(os.path.join(a.runs, "s3test_*_django-b6_meta")):
    for r in lines(os.path.join(d, "trials.jsonl")):
        if r["condition"] in ("none", "graph") and not r.get("error"):
            trial.setdefault(r["key"], r)
result = {(r["task"], r["key"]): r for r in lines(os.path.join(a.h3, "h3_results.jsonl"))}
n, reads, seen, other = Counter(), [], set(), Counter()
for j in lines(os.path.join(a.h3, "h3_jobs.trials.jsonl")):
    if not j["task"].startswith("django-b6"): continue
    res = result[(j["task"], j["key"])]
    for k in j["trials"]:
        r = trial[k]; t = task[r["unit_id"]]; c = r["condition"]
        ok = bool((r.get("metrics") or r.get("score") or {}).get("core_ok_s3")); cell = (t["rule"], c, ok)
        n[cell + ("trials",)] += 1
        if res["result"] in ("pass", "unchanged"): continue
        n[cell + ("failed",)] += 1
        code = (r.get("parsed") or {}).get("code") or ""
        name = re.search(r"def\s+(\w+)", t["code"]).group(1); f = [x["test"].split(".")[-1] for x in res.get("failing", [])]
        msg = t["rule"] == "J3" and re.search(r"assert(Raises|Warns)Message", code) and name.startswith("test") and res.get("n_failing") == 1 and f == [name]
        if msg:
            n[cell + ("message",)] += 1
            if t["task_id"] not in seen: seen.add(t["task_id"]); reads.append((int(t["rank"]), t, code, r["model"], c, res["failing"]))
        else: other[(t["rule"], c, res["result"], "test itself" if f == [name] else "other tests")] += 1
rows = [dict(rule=k[0], condition=k[1], core_ok=k[2], trials=n[k + ("trials",)], failed=n[k + ("failed",)], message=n[k + ("message",)]) for k in sorted({x[:3] for x in n})]
json.dump({"rows": rows, "other_failures": [list(k) + [v] for k, v in sorted(other.items())], "tasks_with_message_failure": len(seen)}, open(a.json, "w"), indent=1)
md = ["# Kinds of failure in the tests of Django B6 (addendum S3-A2)", "", "| rule | condition | core_ok_s3 | trials | failed | message failures |", "|---|---|---|---|---|---|"]
md += ["| %(rule)s | %(condition)s | %(core_ok)s | %(trials)d | %(failed)d | %(message)d |" % r for r in rows]
md += ["", "Failures that are not message failures: " + "; ".join("%s %d" % (" / ".join(k), v) for k, v in sorted(other.items())), "", "Tasks with a message failure: %d" % len(seen)]
open(a.out, "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md))
for x in sorted(reads, key=lambda x: x[0])[:a.read]: print("\n=====", x[0], x[1]["path"], x[3], x[4], x[5], "\n--- original\n" + x[1]["code"], "\n--- output\n" + x[2])
