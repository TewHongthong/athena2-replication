#!/usr/bin/env python3
"""Study 3 B6 pool scan (read only): candidate real violations of the non-naming rules, per unit.

Rules
  godot    G1  std:: container, string, smart pointer and related types (the restricted list of the study)
           G6  error macro without a message variant
  mozilla  M2  NS_ENSURE_* macro
  odoo     O1  cr.commit() ; O2  _() with formatting inside or outside, or a non-literal argument
  django   J2  f-string with an expression that is not a plain name or attribute chain
           J3  self.assertRaises / self.assertWarns in a test

A candidate is "in a unit" when a unit that the benchmark would accept contains its line: a function or method
unit (extractor of the Athena curation package) of 6 to N lines with no parse error inside, N = 40 (Studies 1
and 2) or 60 (D23). The task of the benchmark is the unit; several candidates in one unit give one task.
The summary reports, per rule and sub-category, for N = 40 and N = 60:
  hits, hits in a unit, tasks (units), files, max tasks with at most 3 tasks per file, tasks with one hit only.

Nothing in the scanned tree is changed.

  python3 -I s3_b6_scan.py godot --root <checkout> --out <dir> --curation <dir>
"""
import argparse
import bisect
import ast
import collections
import json
import multiprocessing
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s3_naming_scan as base  # noqa: E402

CAPS = (40, 60)
CPP_EXT = base.CPP_EXT

# ------------------------------------------------------------------------------------------------ c++ text

G1_NAMES = {"vector", "string", "wstring", "map", "unordered_map", "set", "unordered_set", "list", "deque",
            "array", "pair", "tuple", "optional", "variant", "function", "shared_ptr", "unique_ptr"}
G_ERR = re.compile(r"\b((?:ERR_FAIL|ERR_CONTINUE|ERR_BREAK|CRASH_COND|CRASH_BAD_INDEX|CRASH_BAD_UNSIGNED_INDEX|"
                   r"CRASH_NOW)[A-Z_]*)\s*\(")


def strip_cpp(src):
    """Blank comments and string/char literals, keep newlines."""
    out = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c == "/" and nxt == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        elif c == "R" and nxt == '"':
            m = re.match(r'R"([^(\s]{0,16})\(', src[i:])
            if m:
                end = src.find(")" + m.group(1) + '"', i)
                j = n if end < 0 else end + len(m.group(1)) + 2
                out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
                i = j
            else:
                out.append(c)
                i += 1
        elif c in "\"'":
            if c == "'" and i > 0 and src[i - 1].isalnum() and nxt.isalnum() and src[i - 1].isdigit():
                out.append(c)
                i += 1
                continue
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            out.append("".join(ch if ch == "\n" else " " for ch in src[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


# ------------------------------------------------------------------------------------------------ units

def unit_table(ff):
    """[(start_line0, end_line0, n_lines, has_error)] of every unit of the file."""
    ls = ff.line_starts
    out = []
    for u in ff.units:
        n = u.end_line - u.start_line + 1
        a = ls[u.start_line]
        b = ls[u.end_line + 1] - 1 if u.end_line + 1 < len(ls) else len(ff.src)
        err = any(x < b and y > a for x, y in ff.error_spans)
        out.append((u.start_line, u.end_line, n, err))
    return out


def best_units(table, line0):
    """The smallest unit that contains the line and is acceptable at each cap: {cap: (start, end, n) or None}."""
    res = {}
    for cap in CAPS:
        best = None
        for sl, el, n, err in table:
            if sl <= line0 <= el and 6 <= n <= cap and not err:
                if best is None or n < best[2]:
                    best = (sl, el, n)
        res[cap] = best
    return res


def pack(rule, sub, scope, line1, table, extra="", sig=None):
    """One hit. `sig(unit_start_line0)` tells that the hit lies in the signature of that unit; the signature of a
    unit stays unchanged in the task (D23), so such a hit does not make the unit a task."""
    bu = best_units(table, line1 - 1)
    r = [rule, sub, scope, line1]
    in_sig = False
    for cap in CAPS:
        b = bu[cap]
        if b and sig is not None and sig(b[0]):
            in_sig = True
            b = None
        r += [b[0] + 1, b[1] + 1] if b else [0, 0]
    r.append(("sig" if in_sig else "") + extra)
    return tuple(r)


# ------------------------------------------------------------------------------------------------ godot, mozilla

def scan_cpp(mode, rel, content):
    S = base._S
    ff = S["lang_ts"].extract("cpp", rel, content, S["ts"])
    if not ff.parse_ok:
        return {"hits": [], "err": 1}
    table = unit_table(ff)
    text = content.decode("utf-8", errors="replace")
    s = strip_cpp(text)
    nl = [i for i, ch in enumerate(s) if ch == "\n"]
    raw_lines = text.split("\n")

    def lineno(pos):
        return bisect.bisect_left(nl, pos) + 1

    def sigf(pos):
        def f(sl0):
            off = nl[sl0 - 1] + 1 if sl0 > 0 else 0
            b = s.find("{", off)
            return b != -1 and pos < b
        return f

    hits = []
    if mode == "godot":
        for m in re.finditer(r"\bstd::(\w+)", s):
            if m.group(1) in G1_NAMES:
                hits.append(pack("G1", m.group(1), "src", lineno(m.start()), table, sig=sigf(m.start())))
        if not rel.endswith("core/error/error_macros.h"):
            for m in G_ERR.finditer(s):
                name = m.group(1)
                if name.endswith("_MSG") or "_MSG_" in name or name.endswith("EDMSG"):
                    continue
                hits.append(pack("G6", name, "src", lineno(m.start()), table, sig=sigf(m.start())))
    else:
        for m in re.finditer(r"\b(NS_ENSURE_[A-Z_]+)\s*\(", s):
            ln = lineno(m.start())
            if re.match(r"\s*#\s*define", raw_lines[ln - 1]):
                continue
            hits.append(pack("M2", m.group(1), "src", ln, table, sig=sigf(m.start())))
    return {"hits": hits, "err": int(bool(ff.error_spans))}


# ------------------------------------------------------------------------------------------------ python

def _is_cr(node):
    if isinstance(node, ast.Name):
        return node.id in ("cr", "_cr", "new_cr")
    if isinstance(node, ast.Attribute):
        return node.attr in ("cr", "_cr")
    return False


def _is_translate(func):
    if isinstance(func, ast.Name) and func.id in ("_", "_lt"):
        return True
    return (isinstance(func, ast.Attribute) and func.attr == "_" and isinstance(func.value, ast.Attribute)
            and func.value.attr == "env")


def _simple_ref(node):
    while isinstance(node, ast.Attribute):
        node = node.value
    return isinstance(node, ast.Name)


def scan_py(mode, rel, content):
    S = base._S
    ff = S["lang_python"].extract(content)
    if not ff.parse_ok:
        return {"hits": [], "err": 1}
    try:
        tree = ast.parse(content.decode("utf-8", errors="replace"))
    except (SyntaxError, ValueError):
        return {"hits": [], "err": 1}
    table = unit_table(ff)
    lines = content.decode("utf-8", errors="replace").split("\n")
    parts = rel.split("/")
    hits = []
    if mode == "odoo":
        scope = "tests" if ("tests" in parts[:-1] or "test" in parts[:-1]) else "src"
        parent = {}
        for node in ast.walk(tree):
            for ch in ast.iter_child_nodes(node):
                parent[ch] = node
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            ln = node.lineno
            if isinstance(f, ast.Attribute) and f.attr == "commit" and _is_cr(f.value):
                near = " ".join(lines[max(0, ln - 3): ln])
                sub = "commented" if "#" in near else "plain"
                hits.append(pack("O1", sub, scope, ln, table))
            if _is_translate(f) and node.args:
                a = node.args[0]
                near = " ".join(lines[max(0, ln - 2): ln])
                dis = "disabled" if re.search(r"pylint:\s*disable|noqa", near) else ""
                sub = None
                if isinstance(a, ast.JoinedStr):
                    sub = "fstring_inside"
                elif isinstance(a, ast.BinOp) and isinstance(a.op, (ast.Mod, ast.Add)):
                    sub = "format_concat_inside"
                elif isinstance(a, ast.Call) and isinstance(a.func, ast.Attribute) and a.func.attr == "format":
                    sub = "format_inside"
                elif not isinstance(a, ast.Constant):
                    sub = "non_literal"
                if sub:
                    hits.append(pack("O2", sub, scope, ln, table, dis))
                par = parent.get(node)
                if isinstance(par, ast.BinOp) and isinstance(par.op, ast.Mod) and par.left is node:
                    hits.append(pack("O2", "percent_outside", scope, ln, table, dis))
                if isinstance(par, ast.Attribute) and par.attr == "format":
                    hits.append(pack("O2", "format_outside", scope, ln, table, dis))
    else:                                                       # django: django/ and tests/ only
        if parts[0] not in ("django", "tests"):
            return {"hits": [], "err": int(bool(ff.error_spans))}
        in_test = parts[0] == "tests"
        scope = "tests" if in_test else "src"
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                for v in node.values:
                    if isinstance(v, ast.FormattedValue) and not _simple_ref(v.value):
                        hits.append(pack("J2", type(v.value).__name__, scope, v.value.lineno, table))
            if (in_test and isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
                    and node.func.attr in ("assertRaises", "assertWarns")):
                exc = "other"
                if node.args:
                    a = node.args[0]
                    nm = a.attr if isinstance(a, ast.Attribute) else (a.id if isinstance(a, ast.Name) else "")
                    exc = "DoesNotExist" if nm.endswith("DoesNotExist") else "other"
                hits.append(pack("J3", node.func.attr + ":" + exc, scope, node.lineno, table))
    return {"hits": hits, "err": int(bool(ff.error_spans))}


def work(args):
    mode, root_dir, rel = args
    try:
        with open(os.path.join(root_dir, rel), "rb") as fh:
            content = fh.read()
        r = scan_cpp(mode, rel, content) if mode in ("godot", "mozilla") else scan_py(mode, rel, content)
        r["rel"] = rel
        return r
    except Exception as e:
        return {"rel": rel, "fail": f"{type(e).__name__}: {e}"[:200]}


# ------------------------------------------------------------------------------------------------ summary

def stats(records, cap_idx):
    """records: [(path, hit)]; hit = (rule, sub, scope, line, u40s, u40e, u60s, u60e, extra)."""
    k = 4 + 2 * cap_idx
    in_unit = [(p, h) for p, h in records if h[k] > 0]
    units = collections.defaultdict(list)
    for p, h in in_unit:
        units[(p, h[k], h[k + 1])].append(h)
    perfile = collections.Counter(p for p, _s, _e in units)
    return {"hits": len(records), "hits_in_unit": len(in_unit), "tasks": len(units), "files": len(perfile),
            "max_tasks_cap3": sum(min(3, n) for n in perfile.values()),
            "tasks_one_hit": sum(1 for v in units.values() if len(v) == 1),
            "max_tasks_cap3_one_hit": sum(min(3, n) for n in collections.Counter(
                p for (p, _s, _e), v in units.items() if len(v) == 1).values())}


def summarize(allrec):
    out = {}
    groups = collections.defaultdict(list)
    for p, h in allrec:
        groups[h[0]].append((p, h))
        groups[(h[0], "scope=" + h[2])].append((p, h))
        groups[(h[0], "sub=" + h[1])].append((p, h))
        if h[8]:
            groups[(h[0], "flag=" + h[8])].append((p, h))
    for key, recs in sorted(groups.items(), key=lambda kv: str(kv[0])):
        name = key if isinstance(key, str) else key[0] + "|" + key[1]
        out[name] = {f"unit{cap}": stats(recs, i) for i, cap in enumerate(CAPS)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["godot", "mozilla", "odoo", "django"])
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--curation", required=True)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    mode, root_dir = a.mode, os.path.abspath(a.root)
    os.makedirs(a.out, exist_ok=True)
    files, big, vendored = base.list_files(mode, root_dir)
    if a.limit:
        files = files[:a.limit]
    t0 = time.time()
    allrec, fails, err_files, n_done = [], [], 0, 0
    with multiprocessing.Pool(a.jobs, initializer=base._init, initargs=(os.path.abspath(a.curation), mode)) as pool:
        for r in pool.imap_unordered(work, [(mode, root_dir, f) for f in files], chunksize=8):
            n_done += 1
            if "fail" in r:
                fails.append((r["rel"], r["fail"]))
                continue
            err_files += r.get("err", 0)
            allrec.extend((r["rel"], h) for h in r["hits"])
            if n_done % 2000 == 0:
                print(f"  {n_done}/{len(files)} files, {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
    allrec.sort(key=lambda x: (x[0], x[1][3], x[1][0], x[1][1]))
    meta = {"mode": mode, "root": root_dir, "head": base.head_of(root_dir), "files_scanned": len(files),
            "files_over_size_limit": big, "files_failed": len(fails), "files_with_parse_errors": err_files,
            "seconds": round(time.time() - t0, 1), "script_sha256_16": base.sha16(os.path.abspath(__file__)),
            "base_script_sha256_16": base.sha16(base.__file__), "caps": list(CAPS),
            "libtsall_sha256_16": base.sha16(os.path.join(a.curation, "libtsall.so")),
            "python": sys.version.split()[0], "vendored_dirs_skipped": vendored}
    with open(os.path.join(a.out, f"{mode}_b6_hits.tsv"), "w", encoding="utf-8") as fh:
        fh.write("path\trule\tsub\tscope\tline\tunit40_start\tunit40_end\tunit60_start\tunit60_end\tflag\n")
        for p, h in allrec:
            fh.write("\t".join([p, h[0], h[1], h[2], str(h[3]), str(h[4]), str(h[5]), str(h[6]), str(h[7]),
                                h[8]]) + "\n")
    with open(os.path.join(a.out, f"{mode}_b6_summary.json"), "w") as fh:
        json.dump({"meta": meta, "failures": fails[:50], "stats": summarize(allrec)}, fh, indent=1)
    print(json.dumps({"meta": meta, "rules": {k: v["unit60"] for k, v in summarize(allrec).items() if "|" not in k}},
                     indent=1))


if __name__ == "__main__":
    main()
