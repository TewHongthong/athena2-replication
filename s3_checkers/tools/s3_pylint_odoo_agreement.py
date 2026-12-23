#!/usr/bin/env python3
"""Agreement report: pylint-odoo against the own checkers for O1 and O2 (Study 3, D45).

Two steps. Both read the Odoo checkout at the pinned commit; nothing in it is changed.

  run      pylint-odoo on the Python files of the scan scope of the Odoo pair; the messages of the checks that
           belong to O1 (invalid-commit) and O2 (translation-*) are written as JSON, one file per chunk of files.
           --scope hits   only the files that hold a candidate of the scan (a few minutes)
           --scope src    every source file of the scan scope (test directories left out)
           --scope all    every file of the scan scope, test directories included
  compare  pylint-odoo messages against (a) the candidates of the scan (s3_b6_scan.py, the lines the pool is built
           from), (b) the own checker s3_rules.violations run on whole files, and (c) the tasks of the Odoo B6 pool
           (one unit each). A message and a violation agree when they are on the same line (exact) or within
           --window lines (default 3, for calls that span several lines).

Outputs hold paths, line numbers, rule names and message names. They hold no repository code unless
--with-excerpt is given; that file is for local use and is not committed or distributed.

  python3 -I s3_pylint_odoo_agreement.py run --root <odoo> --out <dir> --hits odoo_b6_hits.tsv --scope hits
  python3 -I s3_pylint_odoo_agreement.py compare --root <odoo> --pylint <dir> --hits odoo_b6_hits.tsv \
          --pool odoo-b6_pool.tsv --out <dir>
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import os
import platform
import shlex
import subprocess
import sys
import time

PINNED_ODOO = "65afaad766f31102688257ec09e44414204ffb08"
O1_SYMBOLS = ("invalid-commit",)
O2_SYMBOLS = ("translation-contains-variable", "translation-fstring-interpolation",
              "translation-format-interpolation", "translation-format-truncated", "translation-injection",
              "translation-not-lazy", "translation-positional-used", "translation-too-few-args",
              "translation-too-many-args", "translation-unsupported-format")
FAMILY = {"O1": frozenset(O1_SYMBOLS), "O2": frozenset(O2_SYMBOLS)}
ENABLE = list(O1_SYMBOLS + O2_SYMBOLS)
HERE = os.path.dirname(os.path.abspath(__file__))


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()[:16]


def norm(path):
    return os.path.normpath(path).replace(os.sep, "/").replace("\\", "/")


def scope_of(rel):
    """The scan's rule: a directory called tests or test anywhere above the file."""
    parts = rel.split("/")[:-1]
    return "tests" if ("tests" in parts or "test" in parts) else "src"


def read_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            f += [""] * (len(head) - len(f))
            rows.append(dict(zip(head, f)))
    return rows


def git_head(root):
    r = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def scan_files(root, naming_scan):
    spec = importlib.util.spec_from_file_location("s3_naming_scan", naming_scan)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    files, _big, _vendored = mod.list_files("odoo", root)
    return [norm(f) for f in files]


# ------------------------------------------------------------------------------------------------------- run

def cmd_run(a):
    root = os.path.abspath(a.root)
    head = git_head(root)
    if a.expect and head != a.expect:
        sys.exit(f"the checkout is at {head or 'unknown'}, not at the pinned commit {a.expect}")
    files = scan_files(root, a.naming_scan)
    if a.scope == "hits":
        if not a.hits:
            sys.exit("--scope hits needs --hits")
        wanted = {norm(r["path"]) for r in read_tsv(a.hits) if r["rule"] in FAMILY and r["scope"] == "src"}
        files = [f for f in files if f in wanted]
    elif a.scope == "src":
        files = [f for f in files if scope_of(f) == "src"]
    if a.limit:
        files = files[:a.limit]
    if not files:
        sys.exit("no files to check")
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "pylint_files.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(files) + "\n")
    base = shlex.split(a.pylint_cmd) + [
        "--load-plugins=pylint_odoo", "--disable=all", "--enable=" + ",".join(ENABLE),
        "--valid-odoo-versions=" + a.odoo_version, "--output-format=json2", "--reports=n", "--score=n",
        "--persistent=n", "--jobs=" + str(a.jobs)]
    env = dict(os.environ)
    if a.pythonpath:
        env["PYTHONPATH"] = root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    chunks = [files[i:i + a.chunk] for i in range(0, len(files), a.chunk)]
    t0 = time.time()
    codes, symbols = [], collections.Counter()
    for i, ch in enumerate(chunks):
        r = subprocess.run(base + ch, cwd=root, env=env, capture_output=True, text=True)
        name = os.path.join(a.out, f"pylint_chunk_{i:03d}")
        with open(name + ".json", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(r.stdout)
        with open(name + ".err", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(r.stderr)
        codes.append(r.returncode)
        try:
            data = json.loads(r.stdout)
        except ValueError:
            sys.exit(f"chunk {i}: pylint wrote no JSON (exit {r.returncode}); see {name}.err")
        for m in (data["messages"] if isinstance(data, dict) else data):
            symbols[m.get("symbol", "?")] += 1
        if r.returncode & 32:
            sys.exit(f"chunk {i}: pylint reported a usage error (exit {r.returncode}); see {name}.err")
        print(f"chunk {i + 1}/{len(chunks)}: {len(ch)} files, exit {r.returncode}, {time.time() - t0:.0f}s",
              file=sys.stderr, flush=True)
    versions = {}
    for dist in ("pylint", "pylint-odoo", "astroid"):
        try:
            from importlib import metadata
            versions[dist] = metadata.version(dist)
        except Exception:                                   # noqa: BLE001 - the report must still be written
            versions[dist] = "unknown"
    info = {"root_head": head, "expect": a.expect, "scope": a.scope, "files": len(files), "chunks": len(chunks),
            "exit_codes": codes, "symbols": dict(sorted(symbols.items())), "enabled": ENABLE,
            "valid_odoo_versions": a.odoo_version, "jobs": a.jobs, "pythonpath_is_root": bool(a.pythonpath),
            "versions": versions, "python": platform.python_version(), "seconds": round(time.time() - t0, 1),
            "hits_file_sha256_16": sha16(a.hits) if a.hits else "", "script_sha256_16": sha16(__file__),
            "command": base}
    with open(os.path.join(a.out, "run_info.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(info, fh, indent=1)
    print(json.dumps({k: info[k] for k in ("files", "exit_codes", "symbols", "versions", "seconds")}, indent=1))
    odd = [s for s in symbols if s not in FAMILY["O1"] | FAMILY["O2"]]
    if odd:
        print("symbols outside the two families (look at them, they may mean an unknown option):", odd)


# --------------------------------------------------------------------------------------------------- compare

def load_pylint(dirpath):
    msgs = []
    for fn in sorted(os.listdir(dirpath)):
        if fn.startswith("pylint_chunk_") and fn.endswith(".json"):
            with open(os.path.join(dirpath, fn), encoding="utf-8") as fh:
                data = json.load(fh)
            for m in (data["messages"] if isinstance(data, dict) else data):
                msgs.append((norm(m["path"]), int(m["line"]), m["symbol"]))
    return msgs


def by_file(pairs):
    d = collections.defaultdict(set)
    for p, ln in pairs:
        d[p].add(ln)
    return d


def near(lines, ln, window):
    return any(abs(x - ln) <= window for x in lines)


def compare_sets(ours, theirs, window):
    """ours, theirs: sets of (path, line). Exact and window agreement, both directions."""
    o_by, t_by = by_file(ours), by_file(theirs)
    exact = ours & theirs
    o_win = {(p, ln) for p, ln in ours if near(t_by.get(p, ()), ln, window)}
    t_win = {(p, ln) for p, ln in theirs if near(o_by.get(p, ()), ln, window)}
    return {"ours": len(ours), "pylint": len(theirs), "exact": len(exact),
            "ours_only_exact": len(ours) - len(exact), "pylint_only_exact": len(theirs) - len(exact),
            f"ours_matched_within_{window}": len(o_win), f"pylint_matched_within_{window}": len(t_win),
            "ours_only_window": len(ours) - len(o_win), "pylint_only_window": len(theirs) - len(t_win)}


def cmd_compare(a):
    sys.path.insert(0, a.checkers)
    import s3_rules as R                                    # noqa: E402
    root = os.path.abspath(a.root)
    msgs = load_pylint(a.pylint)
    with open(os.path.join(a.pylint, "pylint_files.txt"), encoding="utf-8") as fh:
        run_files = [norm(x.strip()) for x in fh if x.strip()]
    run_set = set(run_files)
    hits = [r for r in read_tsv(a.hits) if r["rule"] in FAMILY and r["scope"] == "src" and norm(r["path"]) in run_set]
    window = a.window
    summary = {"meta": {"files_checked_by_pylint": len(run_files), "window": window,
                        "pylint_messages": len(msgs)}, "file_level": {}, "pool": {}}
    lines_out = []                                          # disagreements: view, rule, side, path, line, label, note
    for rule in ("O1", "O2"):
        fam = FAMILY[rule]
        theirs = {(p, ln) for p, ln, s in msgs if s in fam}
        sym_of = collections.defaultdict(set)
        for p, ln, s in msgs:
            if s in fam:
                sym_of[(p, ln)].add(s)
        # (a) the candidates of the scan; a candidate with a pylint-disable comment is listed apart
        scan, scan_subs, scan_supp = set(), collections.defaultdict(set), set()
        for r in hits:
            if r["rule"] != rule:
                continue
            key = (norm(r["path"]), int(r["line"]))
            scan_subs[key].add(r["sub"])
            if r.get("flag") == "disabled":
                scan_supp.add(key)
            else:
                scan.add(key)
        view_a = compare_sets(scan, theirs, window)
        view_a["suppressed_candidates"] = len(scan_supp - scan)
        view_a["suppressed_candidates_flagged_by_pylint"] = len((scan_supp - scan) & theirs)
        # (b) the own checker on whole files
        chk, chk_subs, parse_fail = set(), collections.defaultdict(set), 0
        for f in run_files:
            fp = os.path.join(root, f)
            try:
                with open(fp, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                vs = R.violations(rule, text)
            except (SyntaxError, ValueError):
                parse_fail += 1
                continue
            for v in vs:
                if v.suppressed:
                    continue
                chk.add((f, v.line))
                chk_subs[(f, v.line)].add(v.sub)
        view_b = compare_sets(chk, theirs, window)
        view_b["files_not_parsed"] = parse_fail
        summary["file_level"][rule] = {"scan_candidates_vs_pylint": view_a, "checker_vs_pylint": view_b}
        # by our sub-category and by pylint message (view b, the checker is what scores the study)
        t_by = by_file(theirs)
        subs = collections.defaultdict(lambda: [0, 0, 0])
        for key, ss in chk_subs.items():
            for s in ss:
                subs[s][0] += 1
                subs[s][1] += key in theirs
                subs[s][2] += near(t_by.get(key[0], ()), key[1], window)
        summary["file_level"][rule]["by_checker_sub"] = {
            s: {"n": v[0], "exact": v[1], f"within_{window}": v[2]} for s, v in sorted(subs.items())}
        c_by = by_file(chk)
        syms = collections.defaultdict(lambda: [0, 0, 0])
        for key, ss in sym_of.items():
            for s in ss:
                syms[s][0] += 1
                syms[s][1] += key in chk
                syms[s][2] += near(c_by.get(key[0], ()), key[1], window)
        summary["file_level"][rule]["by_pylint_symbol"] = {
            s: {"n": v[0], "exact": v[1], f"within_{window}": v[2]} for s, v in sorted(syms.items())}
        for key in sorted(chk - theirs):
            lines_out.append(("checker_vs_pylint", rule, "checker_only", key[0], key[1],
                              ",".join(sorted(chk_subs[key])), "within" if near(t_by.get(key[0], ()), key[1], window) else ""))
        for key in sorted(theirs - chk):
            lines_out.append(("checker_vs_pylint", rule, "pylint_only", key[0], key[1],
                              ",".join(sorted(sym_of[key])), "within" if near(c_by.get(key[0], ()), key[1], window) else ""))
    # (c) the tasks of the pool
    pool_rows, pool_out = [], []
    if a.pool:
        pool_rows = [r for r in read_tsv(a.pool) if norm(r["path"]) in run_set]
    msg_by = collections.defaultdict(list)
    for p, ln, s in msgs:
        msg_by[p].append((ln, s))
    per = collections.defaultdict(lambda: collections.Counter())
    for r in pool_rows:
        rule, p = r["stratum"], norm(r["path"])
        start, end, hl = int(r["unit_index"]), int(r["end"]), int(r["hit_line"])
        fam = FAMILY[rule]
        in_unit = [(ln, s) for ln, s in msg_by.get(p, []) if s in fam and start <= ln <= end]
        exact = any(ln == hl for ln, _ in in_unit)
        win = any(abs(ln - hl) <= window for ln, _ in in_unit)
        other = sorted({ln for ln, _ in in_unit if abs(ln - hl) > window})
        with open(os.path.join(root, p), encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        try:
            cv = [v for v in R.violations(rule, "\n".join(lines[start - 1:end])) if not v.suppressed]
        except (SyntaxError, ValueError):
            cv = None
        chk_ok = cv is not None and len(cv) == 1 and cv[0].line + start - 1 == hl
        c = per[(rule, r["hit_sub"])]
        c["tasks"] += 1
        c["pylint_exact"] += exact
        c["pylint_within_window"] += win
        c["pylint_any_in_unit"] += bool(in_unit)
        c["pylint_other_lines_in_unit"] += bool(other)
        c["checker_one_violation_at_hit_line"] += chk_ok
        t = per[(rule, "ALL")]
        t["tasks"] += 1
        t["pylint_exact"] += exact
        t["pylint_within_window"] += win
        t["pylint_any_in_unit"] += bool(in_unit)
        t["pylint_other_lines_in_unit"] += bool(other)
        t["checker_one_violation_at_hit_line"] += chk_ok
        pool_out.append((p, start, end, rule, r["hit_sub"], hl, int(exact), int(win), int(bool(in_unit)),
                         ",".join(sorted({s for _, s in in_unit})), len(other), int(chk_ok)))
        if not win:
            lines_out.append(("pool", rule, "task_not_flagged_by_pylint", p, hl, r["hit_sub"], ""))
    summary["pool"] = {f"{k[0]}|{k[1]}": dict(v) for k, v in sorted(per.items())}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "agreement_summary.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=1)
    with open(os.path.join(a.out, "agreement_lines.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("view\trule\tside\tpath\tline\tlabel\twithin_window\n")
        for row in lines_out:
            fh.write("\t".join(str(x) for x in row) + "\n")
    with open(os.path.join(a.out, "pool_agreement.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("path\tunit_start\tunit_end\tstratum\thit_sub\thit_line\tpylint_exact\tpylint_within_window\t"
                 "pylint_any_in_unit\tpylint_symbols_in_unit\tpylint_other_lines_in_unit\tchecker_ok\n")
        for row in pool_out:
            fh.write("\t".join(str(x) for x in row) + "\n")
    if a.with_excerpt:
        cache = {}
        with open(os.path.join(a.out, "agreement_lines_code.LOCAL_ONLY.tsv"), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write("view\trule\tside\tpath\tline\tlabel\twithin_window\tcode\n")
            for row in lines_out:
                p, ln = row[3], int(row[4])
                if p not in cache:
                    with open(os.path.join(root, p), encoding="utf-8", errors="replace") as src:
                        cache[p] = src.read().split("\n")
                code = cache[p][ln - 1].strip()[:140] if 0 < ln <= len(cache[p]) else ""
                fh.write("\t".join(str(x) for x in row) + "\t" + code + "\n")
    print(json.dumps(summary, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--root", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--hits")
    r.add_argument("--scope", choices=["hits", "src", "all"], default="hits")
    r.add_argument("--expect", default=PINNED_ODOO)
    r.add_argument("--odoo-version", default="20.0")
    r.add_argument("--jobs", type=int, default=0)
    r.add_argument("--chunk", type=int, default=500)
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--pythonpath", action="store_true", help="put the checkout on PYTHONPATH (pylint can then infer odoo imports)")
    r.add_argument("--pylint-cmd", default=shlex.quote(sys.executable) + " -m pylint")
    r.add_argument("--naming-scan", default=os.path.join(os.path.dirname(os.path.dirname(HERE)), "s3_naming_scan.py"))
    c = sub.add_parser("compare")
    c.add_argument("--root", required=True)
    c.add_argument("--pylint", required=True)
    c.add_argument("--hits", required=True)
    c.add_argument("--pool")
    c.add_argument("--out", required=True)
    c.add_argument("--window", type=int, default=3)
    c.add_argument("--checkers", default=os.path.dirname(HERE))
    c.add_argument("--with-excerpt", action="store_true")
    a = ap.parse_args(argv)
    {"run": cmd_run, "compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
