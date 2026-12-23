#!/usr/bin/env python3
"""Run the Django test suite once and record, for every test, which lines of the watched units it executed.

Study 3, H3-S3 (coverage map of Django at the pin). Uses sys.monitoring (Python 3.12 or later) with events only on
the files that hold a task, so the suite runs close to its normal speed.

  COVMAP_WATCH=watch.json COVMAP_OUT=outdir python3 s3_covmap_run.py <django checkout> [runtests arguments]

watch.json: {"<path relative to the checkout>": [[first line, last line, "<task id>"], ...], ...}
Output: outdir/covmap_<pid>.jsonl, one line per test:
  {"test": "<test id>", "sec": <seconds>, "cov": {"<task id>": <number of distinct lines of the task executed>}}
A test counts for a task when it executes at least one line of the task between the first and last line (inclusive).
Lines that run in class-level fixtures (setUpClass, setUpTestData) count for every test of the class; lines that
run at import time (class bodies, decorators) are not attributed to a test.

The watch file holds paths and line numbers only; the output holds test ids, times and counts; no repository code.
"""
import json
import multiprocessing
import os
import runpy
import sys
import time
import unittest

mon = sys.monitoring
TOOL = mon.COVERAGE_ID


def main():
    root = os.path.realpath(sys.argv[1])
    rest = sys.argv[2:]
    settrace_mode = os.environ.get("COVMAP_MODE") == "settrace"      # the independent recorder used to check the first
    watch_rel = json.load(open(os.environ["COVMAP_WATCH"], encoding="utf-8"))
    out_dir = os.environ["COVMAP_OUT"]
    os.makedirs(out_dir, exist_ok=True)
    watch = {os.path.join(root, p): v for p, v in watch_rel.items()}
    state = {"cur": None, "fh": None, "pid": None}
    known = {}                     # filename -> True when watched

    def is_watched(fn):
        r = known.get(fn)
        if r is None:
            r = known[fn] = os.path.realpath(fn) in watch
            if r and fn != os.path.realpath(fn):
                watch[fn] = watch[os.path.realpath(fn)]
        return r

    def on_start(code, offset):
        if is_watched(code.co_filename):
            mon.set_local_events(TOOL, code, mon.events.LINE)
        return mon.DISABLE

    def on_line(code, line):
        cur = state["cur"]
        if cur is not None:
            s = cur.get(code.co_filename)
            if s is None:
                s = cur[code.co_filename] = set()
            s.add(line)
        return mon.DISABLE

    def attribute(cur):
        res = {}
        for fn, lines in cur.items():
            for first, last, tid in watch.get(fn, ()):
                n = sum(1 for ln in lines if first <= ln <= last)
                if n:
                    res[tid] = res.get(tid, 0) + n
        return res

    def writer():
        pid = os.getpid()
        if state["pid"] != pid:
            state["pid"] = pid
            state["fh"] = open(os.path.join(out_dir, f"covmap_{pid}.jsonl"), "a", encoding="utf-8")
        return state["fh"]

    class_cov = {}                 # test class -> lines executed in its class-level fixtures
    orig_class_setup = unittest.suite.TestSuite._handleClassSetUp

    def handle_class_setup(self, test, result):
        outer = state["cur"]
        cur = state["cur"] = {}
        if not settrace_mode:
            mon.restart_events()
        try:
            return orig_class_setup(self, test, result)
        finally:
            state["cur"] = outer
            class_cov[test.__class__] = cur

    unittest.suite.TestSuite._handleClassSetUp = handle_class_setup
    orig_run = unittest.case.TestCase.run

    def run(self, result=None):
        outer = state["cur"]                    # a test that runs other tests (the test-runner tests) nests
        cur = state["cur"] = {fn: set(v) for fn, v in class_cov.get(self.__class__, {}).items()}
        if not settrace_mode:
            mon.restart_events()
        t0 = time.perf_counter()
        try:
            return orig_run(self, result)
        finally:
            sec = time.perf_counter() - t0
            state["cur"] = outer
            if outer is not None:               # the lines of the inner test count for the outer test too
                for fn, lines in cur.items():
                    outer.setdefault(fn, set()).update(lines)
            fh = writer()
            fh.write(json.dumps({"test": self.id(), "sec": round(sec, 4), "cov": attribute(cur)}) + "\n")
            fh.flush()

    unittest.case.TestCase.run = run
    if settrace_mode:
        def tracer(frame, event, arg):
            fn = frame.f_code.co_filename
            if not is_watched(fn):
                return None

            def local(fr, ev, a):
                if ev == "line":
                    cur = state["cur"]
                    if cur is not None:
                        cur.setdefault(fn, set()).add(fr.f_lineno)
                return local
            return local
        sys.settrace(tracer)
    else:
        mon.use_tool_id(TOOL, "s3_covmap")
        mon.register_callback(TOOL, mon.events.PY_START, on_start)
        mon.register_callback(TOOL, mon.events.LINE, on_line)
        mon.set_events(TOOL, mon.events.PY_START)

    # The recorder is installed by patching this process, so the workers of --parallel must be forked from it
    # (Python 3.14 starts them with "forkserver" by default on Linux, which loses the patches).
    if "fork" in multiprocessing.get_all_start_methods():
        multiprocessing.set_start_method("fork", force=True)

    tests_dir = os.path.join(root, "tests")
    os.chdir(tests_dir)
    sys.path.insert(0, tests_dir)
    sys.path.insert(0, root)
    sys.argv = [os.path.join(tests_dir, "runtests.py")] + rest
    runpy.run_path(sys.argv[0], run_name="__main__")


if __name__ == "__main__":
    main()
