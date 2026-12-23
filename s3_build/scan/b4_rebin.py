#!/usr/bin/env python3
"""Study 3 B4: rebin the output of b4_prefilter.py by date and by who made the rename (read only).

Input   JSON written by b4_prefilter.py, the bare history clone it was run on
Output  <out>_pairs.tsv     one row per (commit, file, old, new) with date bin, bulk flag, subject
        <out>_summary.json  counts per date bin, kind and bulk flag

A commit is "bulk" (probably applied by a tool or a project-wide sweep, to be reported separately and not used for
the human-name task H4-S3) when it has at least --bulk-pairs candidate pairs, or its subject matches the pattern of
a sweep. The flag is a pre-selection; the author confirms every commit that is used.

Date bins (author date): before the cutoff of the study, then the dates of the model cut-offs and releases that
matter for the panel (--edges).

  python3 -I b4_rebin.py b4_godot.json godot_hist godot_b4 --kinds param_prefix_added,p_to_r_prefix
"""
import argparse
import collections
import csv
import json
import os
import re
import subprocess
import sys

SWEEP = re.compile(r"clang-tidy|readability-identifier|apply .* rules|\bsweep\b|style:|rename .* (across|everywhere)|"
                   r"codemod|bulk|mass[- ]rename|automatic(ally)?|run(ning)? clang|apply .*format", re.I)


def meta_of(repo, shas):
    out = {}
    for i in range(0, len(shas), 200):
        chunk = shas[i:i + 200]
        p = subprocess.run(["git", "-C", repo, "show", "-s", "--no-patch", "--format=%H%x09%aI%x09%cI%x09%an%x09%s"]
                           + chunk, capture_output=True, text=True, errors="replace", check=True)
        for line in p.stdout.splitlines():
            f = line.split("\t", 4)
            if len(f) == 5:
                out[f[0]] = {"author_date": f[1], "commit_date": f[2], "author": f[3], "subject": f[4]}
    return out


def boundary_of(repo):
    p = os.path.join(repo, "shallow")
    if not os.path.exists(p):
        p = os.path.join(repo, ".git", "shallow")
    return set(open(p).read().split()) if os.path.exists(p) else set()


def bin_of(day, edges):
    """edges: sorted [(date, label)]; the bin is the label of the last edge not after the day."""
    lab = "before_" + edges[0][0]
    for d, name in edges:
        if day >= d:
            lab = name
    return lab


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefilter_json")
    ap.add_argument("repo", help="bare history clone that b4_prefilter.py was run on")
    ap.add_argument("out")
    ap.add_argument("--kinds", default="", help="comma list of kinds to keep (default: all)")
    ap.add_argument("--min-date", default="2026-03-01")
    ap.add_argument("--bulk-pairs", type=int, default=20)
    ap.add_argument("--edges", default="2026-06-01:from_cutoff,2026-09-10:from_deepseek_release",
                    help="DATE:label,... ascending")
    ap.add_argument("--tool-shas", default="", help="comma list of commit prefixes known to be tool sweeps")
    a = ap.parse_args()
    edges = sorted((e.split(":")[0], e.split(":")[1]) for e in a.edges.split(","))
    kinds = {k for k in a.kinds.split(",") if k}
    tool_prefix = [t for t in a.tool_shas.split(",") if t]
    data = json.load(open(a.prefilter_json))
    boundary = boundary_of(a.repo)
    shas = [r["sha"] for r in data["results"]]
    meta = meta_of(a.repo, shas)
    rows, dropped_boundary, dropped_kind = [], 0, 0
    per_commit = collections.Counter()
    for r in data["results"]:
        if r["sha"] in boundary:
            dropped_boundary += 1
            continue
        m = meta.get(r["sha"], {})
        day = (m.get("author_date") or r["date"])[:10]
        if day < a.min_date:
            continue
        for p in r["pairs"]:
            if kinds and p["kind"] not in kinds:
                dropped_kind += 1
                continue
            per_commit[r["sha"]] += 1
            rows.append({"sha": r["sha"], "day": day, "author": m.get("author", ""), "subject": m.get("subject", ""),
                         "file": p["file"], "old": p["old"], "new": p["new"], "kind": p["kind"],
                         "removed_n": p["removed_n"], "added_n": p["added_n"]})
    for x in rows:
        sub = x["kind"]
        if sub == "param_prefix_added":
            sub += ":" + x["new"][:2]
        x["subkind"] = sub
        x["bin"] = bin_of(x["day"], edges)
        x["bulk"] = int(per_commit[x["sha"]] >= a.bulk_pairs or bool(SWEEP.search(x["subject"]))
                        or any(x["sha"].startswith(t) for t in tool_prefix))
    rows.sort(key=lambda x: (x["day"], x["sha"], x["file"], x["old"]))
    with open(a.out + "_pairs.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["sha", "day", "bin", "bulk", "kind", "subkind", "file", "old", "new", "removed_n", "added_n",
                    "author", "subject"])
        for x in rows:
            w.writerow([x["sha"][:12], x["day"], x["bin"], x["bulk"], x["kind"], x["subkind"], x["file"], x["old"],
                        x["new"], x["removed_n"], x["added_n"], x["author"], x["subject"][:120]])

    def agg(sel):
        return {"commits": len({x["sha"] for x in sel}), "pairs": len(sel),
                "unique_renames": len({(x["old"], x["new"]) for x in sel}),
                "files": len({x["file"] for x in sel})}

    summary = {"input": os.path.basename(a.prefilter_json), "kinds_kept": sorted(kinds) or "all",
               "min_date": a.min_date, "edges": edges, "bulk_pairs_threshold": a.bulk_pairs,
               "dropped_boundary_commits": dropped_boundary, "dropped_other_kind_pairs": dropped_kind,
               "total": agg(rows), "by_bin": {}, "by_bin_bulk": {}, "by_bin_subkind": {}, "bulk_commits": []}
    for b in sorted({x["bin"] for x in rows}):
        sel = [x for x in rows if x["bin"] == b]
        summary["by_bin"][b] = agg(sel)
        for flag in (0, 1):
            s2 = [x for x in sel if x["bulk"] == flag]
            summary["by_bin_bulk"][f"{b}|{'bulk' if flag else 'single'}"] = agg(s2)
        for sk in sorted({x["subkind"] for x in sel}):
            summary["by_bin_subkind"][f"{b}|{sk}"] = agg([x for x in sel if x["subkind"] == sk])
    bulk_commits = collections.defaultdict(list)
    for x in rows:
        if x["bulk"]:
            bulk_commits[x["sha"]].append(x)
    for sha, xs in sorted(bulk_commits.items(), key=lambda kv: -len(kv[1])):
        summary["bulk_commits"].append({"sha": sha[:12], "day": xs[0]["day"], "pairs": len(xs),
                                        "files": len({y["file"] for y in xs}), "subject": xs[0]["subject"][:120]})
    json.dump(summary, open(a.out + "_summary.json", "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ("total", "by_bin", "by_bin_bulk", "dropped_boundary_commits")}, indent=1))


if __name__ == "__main__":
    main()
