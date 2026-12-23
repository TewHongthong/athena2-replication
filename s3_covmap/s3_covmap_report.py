#!/usr/bin/env python3
"""Report of the Django coverage map (Study 3, H3-S3).

  python3 s3_covmap_report.py COVMAP_DIR SELECTION.tsv [SELECTION.tsv ...] [--startup SECONDS] [--json out.json]

COVMAP_DIR holds the covmap_<pid>.jsonl files written by s3_covmap_run.py. The selection lists give the side (dev or
test) and the stratum of each task. Writes Markdown on standard output; with --json also a task -> tests map
(ids, seconds and line counts only; no repository code).
"""
import csv
import glob
import json
import os
import statistics as st
import sys


def pct(v, p):
    if not v:
        return 0
    v = sorted(v)
    k = min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))
    return v[k]


def main():
    args = sys.argv[1:]
    startup, json_out = 1.2, None
    if "--startup" in args:
        i = args.index("--startup"); startup = float(args[i + 1]); del args[i:i + 2]
    if "--json" in args:
        i = args.index("--json"); json_out = args[i + 1]; del args[i:i + 2]
    cov_dir, sels = args[0], args[1:]

    tasks = {}
    for path in sels:
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                tid = f"{r['pair']}:{r['side']}:{r['rank']}"
                tasks[tid] = {"pair": r["pair"], "side": r["side"], "stratum": r["stratum"], "path": r["path"],
                              "lines": int(r["unit_lines"])}

    tests = {}
    bad = 0
    for f in sorted(glob.glob(os.path.join(cov_dir, "covmap_*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                bad += 1
                continue
            old = tests.get(r["test"])
            if old is None:
                tests[r["test"]] = r
            else:                                   # the same test id twice (subtests or reruns): keep the union
                old["sec"] += r["sec"]
                for k, v in r["cov"].items():
                    old["cov"][k] = max(old["cov"].get(k, 0), v)
    by_task = {t: [] for t in tasks}
    for r in tests.values():
        for tid, n in r["cov"].items():
            if tid in by_task:
                by_task[tid].append((r["test"], r["sec"], n))

    total_sec = sum(r["sec"] for r in tests.values())
    print("# Django coverage map\n")
    print(f"Tests recorded: {len(tests)} (lines not JSON: {bad}); sum of test seconds {total_sec:.0f} s.")
    print(f"Tasks: {len(tasks)}; tasks with at least one covering test: {sum(1 for v in by_task.values() if v)}.\n")

    print("| pair | side | stratum | tasks | no test | tests per task: median / p90 / max | seconds of the selected tests: median / p90 / max |")
    print("|---|---|---|---|---|---|---|")
    keys = sorted({(t["pair"], t["side"], t["stratum"]) for t in tasks.values()})
    keys += [(p, s, "all") for p in sorted({t["pair"] for t in tasks.values()}) for s in ("dev", "test")]
    for pair, side, stratum in sorted(keys, key=lambda k: (k[0], k[1], k[2] != "all", k[2])):
        ids = [t for t, v in tasks.items() if v["pair"] == pair and v["side"] == side and (stratum == "all" or v["stratum"] == stratum)]
        if not ids:
            continue
        n_tests = [len(by_task[t]) for t in ids]
        secs = [sum(x[1] for x in by_task[t]) for t in ids]
        print(f"| {pair} | {side} | {stratum} | {len(ids)} | {sum(1 for n in n_tests if n == 0)} | "
              f"{st.median(n_tests):.0f} / {pct(n_tests, .9)} / {max(n_tests)} | {st.median(secs):.1f} / {pct(secs, .9):.1f} / {max(secs):.1f} |")

    # effort of H3-S3: selection and none only, test split, 5 models, 3 rounds; development 1 round
    print("\n## Effort of the behaviour check (upper bound: every output is run; identical outputs run once in the study)\n")
    print(f"Per run: {startup:.1f} s start-up + the seconds of the selected tests (one process, one core).")
    tot = {}
    for side, rounds in (("test", 3), ("dev", 1)):
        ids = [t for t, v in tasks.items() if v["side"] == side]
        runs = len(ids) * 2 * 5 * rounds
        sec_tasks = [sum(x[1] for x in by_task[t]) for t in ids]
        sec = sum((startup + s) for s in sec_tasks) * 2 * 5 * rounds
        tot[side] = (runs, sec)
        print(f"- {side}: {len(ids)} tasks x 2 conditions x 5 models x {rounds} round(s) = {runs} runs, about {sec / 3600:.1f} core-hours")
    base = sum((startup + sum(x[1] for x in by_task[t])) for t in tasks)
    print(f"- before the change, one run per task: {len(tasks)} runs, about {base / 3600:.2f} core-hours")
    print(f"- all: about {(tot['test'][1] + tot['dev'][1] + base) / 3600:.1f} core-hours")

    if json_out:
        out = {t: {"task": tasks[t], "tests": sorted(by_task[t], key=lambda x: x[0])} for t in tasks}
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump(out, fh)


if __name__ == "__main__":
    main()
