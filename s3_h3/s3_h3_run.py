#!/usr/bin/env python3
"""H3-S3: apply the outputs of Study 3 to Django at the pin and run the tests that cover each unit.

For every task with a covering test (the coverage map) whose selected tests take at most --time-cap seconds, and
every distinct output of the trials of that task, the output is applied to a copy of the checkout, the selected
tests are run before and after, and the task passes when every test that passed before still passes.

    python3 s3_h3_run.py --repo DJANGO --work WORKDIR --out OUTDIR \
        --selection out_b5/django-b5_selection.tsv out_b6/django-b6_selection.tsv --map cov_tasks.json \
        --trials RUN1/trials.jsonl RUN2/trials.jsonl [--conditions none,graph] [--workers 2]

Controls (no model output): --control rename_suffix (B5: new name = old name + _zz) | identity (B6: unit unchanged,
run anyway) | break_body (B6: body replaced by a raise) | def_only (B5: only the definition is renamed).
Python 3.12 or later and the dependencies of the Django test suite (asgiref, sqlparse, tblib) are needed.
Results: OUTDIR/h3_results.jsonl (one line per task and output), OUTDIR/h3_jobs.<control or trials>.jsonl (the trials of each output),
OUTDIR/h3_baseline.json (the tests that passed before each task).  The run can be stopped and started again.
"""
import argparse
import ast
import csv
import hashlib
import json
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s3_h3_apply as A  # noqa: E402


# ------------------------------------------------------------------------------------------------ inputs
def load_selection(paths):
    rows = {}
    for p in paths:
        with open(p, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                rows[f"{r['pair']}:{r['side']}:{r['rank']}"] = r
    return rows


def eligible_tasks(rows, cov, cap):
    """Tasks with a covering test and selected tests of at most `cap` seconds, and the reasons for the others."""
    ok, left = {}, {}
    for tid, r in rows.items():
        c = cov.get(tid)
        if not c or not c.get("tests"):
            left[tid] = "no_covering_test"
            continue
        secs = sum(t[1] for t in c["tests"])
        if secs > cap:
            left[tid] = "over_time_cap"
            continue
        ok[tid] = {"tests": [t[0] for t in c["tests"]], "seconds": secs}
    return ok, left


def out_key(kind, value):
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:12]


def jobs_from_trials(paths, rows, ok, conditions, only_split):
    by_unit = {(r["pair"], r["unit_sha256"]): tid for tid, r in rows.items()}
    jobs = {}  # (tid, key) -> {"kind", "value", "trials": [...], "parse_ok": bool}
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                t = json.loads(line)
                if t.get("error") or t.get("condition") not in conditions:
                    continue
                tid = by_unit.get((t["pair"], t["unit_sha256"]))
                if tid is None or tid not in ok:
                    continue
                if only_split and rows[tid]["side"] != only_split:
                    continue
                kind = "rename" if t["task"] == "rename" else "rewrite"
                m = t.get("metrics") or {}
                parsed = t.get("parsed") or {}
                if not m.get("parse_ok") or not parsed:
                    key, value, parse_ok = "noparse", "", False
                elif kind == "rename":
                    value = parsed.get("suggested_name") or ""
                    key, parse_ok = out_key(kind, value), True
                else:
                    value = parsed.get("code") or ""
                    key, parse_ok = out_key(kind, value), True
                j = jobs.setdefault((tid, key), {"kind": kind, "value": value, "trials": [], "parse_ok": parse_ok})
                j["trials"].append(t["key"])
    return jobs


def control_jobs(mode, rows, ok):
    jobs = {}
    for tid in ok:
        r = rows[tid]
        if mode in ("rename_suffix", "def_only") and r["pair"].endswith("b5"):
            jobs[(tid, mode)] = {"kind": "rename", "value": r["target_name"] + "_zz", "trials": [], "parse_ok": True, "control": mode}
        elif mode in ("identity", "break_body") and r["pair"].endswith("b6"):
            jobs[(tid, mode)] = {"kind": "rewrite", "value": "", "trials": [], "parse_ok": True, "control": mode}
    return jobs


# ------------------------------------------------------------------------------------------------ one worker
class Worker:
    def __init__(self, src_repo, work, idx, python, cap):
        self.python = python
        self.cap = cap
        self.root = os.path.join(work, f"w{idx}", "django")
        if not os.path.isdir(os.path.join(self.root, "tests")):
            shutil.copytree(src_repo, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
        self.repo = A.Repo(self.root)
        self.tmp = tempfile.mkdtemp(prefix="h3out_")

    def _write(self, edits):
        saved = {}
        for rel, text in edits.items():
            saved[rel] = self.repo.text(rel)
            with open(os.path.join(self.root, rel), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
        return saved

    def _restore(self, saved):
        for rel, text in saved.items():
            with open(os.path.join(self.root, rel), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)

    def run_tests(self, labels, timeout):
        res = {}
        status = "done"
        for i in range(0, len(labels), 1200):
            out = os.path.join(self.tmp, f"r{os.getpid()}.jsonl")
            if os.path.exists(out):
                os.remove(out)
            env = dict(os.environ)
            env["S3_H3_OUT"] = out
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            cmd = [self.python, os.path.join(HERE, "s3_h3_testrunner.py"), self.root, "--parallel", "1", "-v", "0"] + labels[i:i + 1200]
            try:
                subprocess.run(cmd, cwd=self.root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)
            except subprocess.TimeoutExpired:
                status = "timeout"
            if os.path.exists(out):
                with open(out, encoding="utf-8") as fh:
                    for line in fh:
                        d = json.loads(line)
                        res[d["id"]] = d["status"]
        return res, status

    def baseline(self, labels, runs=2):
        sets = []
        for _ in range(runs):
            res, st = self.run_tests(labels, self.cap * 4 + 120)
            if st != "done":
                return None
            sets.append({k for k, v in res.items() if v == "ok"})
        keep = set.intersection(*sets)
        return sorted(keep)

    def edits_for(self, row, job):
        c = job.get("control")
        if job["kind"] == "rename":
            if c == "def_only":
                return def_only_rename(self.repo, row, job["value"])
            return A.apply_rename(self.repo, row, job["value"])
        if c == "identity":
            return {}
        if c == "break_body":
            return break_body(self.repo, row)
        return A.apply_rewrite(self.repo, row, job["value"])

    def do_job(self, tid, key, row, job, labels, passing):
        t0 = time.time()
        rec = {"task": tid, "key": key, "kind": job["kind"], "n_before": len(passing)}
        if not job["parse_ok"]:
            rec["result"] = "no_parse"
            return rec
        if job["kind"] == "rename" and not job.get("control") and job["value"] == row["target_name"]:
            rec["result"] = "unchanged"
            return rec
        try:
            edits = self.edits_for(row, job)
            if edits:
                A.check_parses(edits)
        except A.ApplyError as e:
            rec["result"], rec["detail"] = "apply_error", str(e)[:200]
            return rec
        except SyntaxError as e:
            rec["result"], rec["detail"] = "apply_error", f"syntax: {e.msg}"
            return rec
        if not job.get("control") and edits and all(self.repo.text(r) == t for r, t in edits.items()):
            rec["result"] = "unchanged"
            return rec
        rec["files_changed"] = len(edits)
        new = job["value"] if job["kind"] == "rename" else None
        old = row.get("target_name")
        want = [translate(i, old, new) if new else i for i in passing]
        saved = self._write(edits)
        try:
            res, st = self.run_tests([translate(i, old, new) if new else i for i in labels], self.cap * 4 + 120)
        finally:
            self._restore(saved)
            for rel in saved:
                self.repo.forget(rel)
        bad = [(i, res.get(i, "missing")) for i in want if res.get(i) != "ok"]
        rec["n_failing"] = len(bad)
        rec["failing"] = [{"test": i, "status": s} for i, s in bad[:5]]
        rec["result"] = "timeout" if st == "timeout" else ("pass" if not bad else "fail")
        rec["seconds"] = round(time.time() - t0, 1)
        return rec


def translate(test_id, old, new):
    if not new:
        return test_id
    return ".".join(new if p == old else p for p in test_id.split("."))


def def_only_rename(repo, row, new):
    """Control: only the definition of the identifier is renamed, no use of it."""
    rel, old = row["path"], row["target_name"]
    text = repo.text(rel)
    lines = text.splitlines(keepends=True)
    t = int(row["target_line"])
    pat = re.compile(r"\b(def|class)(\s+)%s\b" % re.escape(old))
    if not pat.search(lines[t - 1]):
        raise A.ApplyError("not a definition")
    lines[t - 1] = pat.sub(lambda m: f"{m.group(1)}{m.group(2)}{new}", lines[t - 1], count=1)
    return {rel: "".join(lines)}


def break_body(repo, row):
    """Control: the body of the unit is replaced by a raise."""
    rel = row["path"]
    a, b = int(row["unit_index"]), int(row["end"])
    text = repo.text(rel)
    lines = text.splitlines(keepends=True)
    seg = "".join(lines[a - 1:b])
    ind = seg[:len(seg) - len(seg.lstrip(" \t"))]
    src = ("if 1:\n" + seg) if ind else seg
    tree = ast.parse(src)
    node = (tree.body[0].body if ind else tree.body)[0]
    off = 1 if ind else 0
    first_stmt = node.body[0]
    first = min([first_stmt.lineno] + [d.lineno for d in getattr(first_stmt, "decorator_list", [])]) - off
    inner = " " * (node.body[0].col_offset)
    new_unit = "".join(lines[a - 1:a - 1 + first - 1]) + f'{inner}raise RuntimeError("s3 control")\n'
    return {rel: "".join(lines[:a - 1]) + new_unit + "".join(lines[b:])}


# ------------------------------------------------------------------------------------------------ the pool
_W = {}


def _init(args):
    idx = mp.current_process()._identity[0] - 1 if mp.current_process()._identity else 0
    _W["w"] = Worker(args["repo"], args["work"], idx, args["python"], args["cap"])


def _task(payload):
    tid, row, labels, jobs, base_known = payload
    w = _W["w"]
    passing = base_known
    out = {"task": tid}
    if passing is None:
        passing = w.baseline(labels)
        out["baseline"] = passing
    if not passing:
        out["records"] = [{"task": tid, "key": k, "kind": j["kind"], "result": "no_baseline", "n_before": 0} for k, j in jobs]
        return out
    recs = []
    for key, job in jobs:
        try:
            recs.append(w.do_job(tid, key, row, job, labels, passing))
        except Exception as e:  # a defect of the tool, not a result
            recs.append({"task": tid, "key": key, "kind": job["kind"], "result": "tool_error", "detail": f"{type(e).__name__}: {e}"[:200]})
    out["records"] = recs
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--selection", nargs="+", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--trials", nargs="*", default=[])
    ap.add_argument("--conditions", default="none,graph")
    ap.add_argument("--split", default="", help="only tasks of this side (dev or test)")
    ap.add_argument("--control", default="")
    ap.add_argument("--time-cap", type=float, default=60.0)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--tasks", default="", help="comma list of task ids")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--python", default=sys.executable)
    a = ap.parse_args(argv)
    if sys.version_info < (3, 12):
        sys.exit("Python 3.12 or later is needed")
    os.makedirs(a.out, exist_ok=True)
    rows = load_selection(a.selection)
    cov = json.load(open(a.map, encoding="utf-8"))
    ok, left = eligible_tasks(rows, cov, a.time_cap)
    if a.tasks:
        keep = set(a.tasks.split(","))
        ok = {k: v for k, v in ok.items() if k in keep}
    if a.split:
        ok = {k: v for k, v in ok.items() if rows[k]["side"] == a.split}
    if a.control:
        jobs = control_jobs(a.control, rows, ok)
    else:
        jobs = jobs_from_trials(a.trials, rows, ok, set(a.conditions.split(",")), a.split)
    with open(os.path.join(a.out, "h3_tasks.json"), "w", encoding="utf-8") as fh:
        json.dump({"eligible": len(ok), "left_out": left, "time_cap": a.time_cap}, fh, indent=1)
    with open(os.path.join(a.out, "h3_jobs.%s.jsonl" % (a.control or "trials")), "w", encoding="utf-8") as fh:
        for (tid, key), j in sorted(jobs.items()):
            fh.write(json.dumps({"task": tid, "key": key, "kind": j["kind"], "trials": j["trials"], "control": j.get("control")}) + "\n")
    res_path = os.path.join(a.out, "h3_results.jsonl")
    base_path = os.path.join(a.out, "h3_baseline.json")
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path, encoding="utf-8"):
            d = json.loads(line)
            done.add((d["task"], d["key"]))
    baselines = json.load(open(base_path)) if os.path.exists(base_path) else {}
    by_task = {}
    for (tid, key), j in jobs.items():
        if (tid, key) not in done:
            by_task.setdefault(tid, []).append((key, j))
    order = sorted(by_task, key=lambda t: -ok[t]["seconds"])
    if a.limit:
        order = order[:a.limit]
    payloads = [(t, rows[t], ok[t]["tests"], by_task[t], baselines.get(t)) for t in order]
    print(f"tasks eligible {len(ok)}, left out {len(left)}; jobs {len(jobs)}, to run {sum(len(by_task[t]) for t in order)} in {len(order)} tasks", flush=True)
    args = {"repo": os.path.realpath(a.repo), "work": os.path.realpath(a.work), "python": a.python, "cap": a.time_cap}
    t0 = time.time()
    n = 0
    with mp.get_context("spawn").Pool(a.workers, initializer=_init, initargs=(args,)) as pool:
        for out in pool.imap_unordered(_task, payloads):
            if "baseline" in out:
                baselines[out["task"]] = out["baseline"]
                json.dump(baselines, open(base_path, "w"))
            with open(res_path, "a", encoding="utf-8") as fh:
                for r in out["records"]:
                    fh.write(json.dumps(r) + "\n")
            n += 1
            print(f"[{n}/{len(order)}] {out['task']} {round(time.time() - t0)}s " + ",".join(r["result"] for r in out["records"][:6]), flush=True)
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
