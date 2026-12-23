#!/usr/bin/env python3
"""How outputs still violate rules O1 (Odoo) and G6 (Godot) (addendum S3-A3). Runs no model.

  python3 analyse_s3_a3.py --runs RUNS --bench BENCH --out ../analysis/s3_a3.md --json ../analysis/s3_a3.json

BENCH is the folder of the task lists and RUNS the folder of the run folders as the harness wrote them. Both hold code of
the repositories and are not distributed; the records written by tools/strip_trials_s3.py are not enough for this script."""
import argparse, json, os, re
from collections import Counter
ap = argparse.ArgumentParser()
for x in ("--runs", "--bench", "--out", "--json"): ap.add_argument(x, required=True)
a = ap.parse_args()
MODELS = ["luna", "gemini31fl", "qwen35_9b_or_s2", "gemma4_s3", "deepseek41f_s3"]
CONDS = ["none", "fulldoc", "section", "chunk", "bm25", "dense", "graph"]
STR = re.compile(r'"(?:[^"\\]|\\.)*"')
def comment_near(code):
    ls = code.split("\n"); out = []
    for i, l in enumerate(ls):
        if re.search(r"\.commit\(\)", l.split("#")[0]):
            out.append("#" in l or any("#" in x for x in ls[max(0, i - 2):i]))
    return out
def kind(rule, old, r):
    m, new = r["metrics"], (r.get("parsed") or {}).get("code") or ""
    if m["core_ok_s3"]: return "ok"
    if not m.get("rule_remains"): return "other failure"
    if m.get("unchanged"): return "unchanged"
    if rule == "O1":
        n, o = new.count("#"), old.count("#")
        return "call kept, comment added" if n > o and any(comment_near(new)) else "call kept, no comment added"
    olds = set(STR.findall(old))
    for l in re.findall(r"\bERR_\w+\s*\([^;]*;", new, re.S):
        if "_MSG" not in l.split("(")[0] and any(s not in olds for s in STR.findall(l)): return "text added, name of the macro kept"
    return "other"
res = {}
for pair, rule in (("odoo-b6", "O1"), ("godot-b6", "G6")):
    code = {t["task_id"]: t["code"] for t in map(json.loads, open(os.path.join(a.bench, pair, "tasks.jsonl"), encoding="utf-8"))}
    for m in MODELS:
        seen = set()
        for r in map(json.loads, open(os.path.join(a.runs, "s3test_%s_%s_meta" % (m, pair), "trials.jsonl"), encoding="utf-8")):
            if r.get("error") or r["key"] in seen or r["rule"] != rule: continue
            seen.add(r["key"]); res.setdefault((rule, m, r["condition"]), Counter())[kind(rule, code[r["unit_id"]], r)] += 1
rows = [dict(rule=k[0], model=k[1], condition=k[2], trials=sum(v.values()), **{"kinds": dict(v)}) for k, v in res.items()]
rows.sort(key=lambda r: (r["rule"], MODELS.index(r["model"]), CONDS.index(r["condition"])))
json.dump(rows, open(a.json, "w"), indent=1)
md = ["# How outputs still violate O1 and G6 (addendum S3-A3)", ""]
for rule in ("O1", "G6"):
    ks = sorted({k for r in rows if r["rule"] == rule for k in r["kinds"]})
    md += ["## " + rule, "", "| model | condition | trials | " + " | ".join(ks) + " |", "|" + "---|" * (3 + len(ks))]
    md += ["| %s | %s | %d | " % (r["model"], r["condition"], r["trials"]) + " | ".join(str(r["kinds"].get(k, 0)) for k in ks) + " |" for r in rows if r["rule"] == rule] + [""]
open(a.out, "w", encoding="utf-8").write("\n".join(md)); print("\n".join(md))
