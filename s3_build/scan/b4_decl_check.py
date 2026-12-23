#!/usr/bin/env python3
"""Study 3 B4: check the pairs of b4_rebin.py against the declarations before and after the commit (read only).

A pair of the pre-filter is a pair of tokens. It is kept as a declaration rename when
  1. the file exists before the commit (first parent),
  2. the old name is declared before the commit as an identifier of the kind of the study
     (Godot: parameter of a function with a body; .NET: method, local function, field kinds) in a unit of the
     benchmark (function unit of 6 to N lines with no parse error; class or struct unit of 6 to 60 lines for the
     field kinds of the .NET runtime), and
  3. the new name is declared after the commit with the same kind in the unit of the same label.
Everything is read with `git show` from the bare history clone; nothing is changed.

  python3 -I b4_decl_check.py godot_b4_d13_pairs.tsv godot_hist godot cpp out_prefix --curation <dir>
"""
import argparse
import collections
import csv
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import s3_naming_scan as base  # noqa: E402

CAPS = (40, 60)
CS_FIELDS = {"instance_field", "static_field", "threadstatic_field", "public_field"}


def show(repo, rev, path):
    p = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def smallest_unit(pool, line0):
    best = None
    for u in pool:
        if u.start_line <= line0 <= u.end_line and (best is None or u.end_line - u.start_line < best.end_line - best.start_line):
            best = u
    return best


def accepted(ff, u, hi, lo=6):
    n = u.end_line - u.start_line + 1
    if n < lo or n > hi:
        return False
    ls = ff.line_starts
    a = ls[u.start_line]
    b = ls[u.end_line + 1] - 1 if u.end_line + 1 < len(ls) else len(ff.src)
    return not any(x < b and y > a for x, y in ff.error_spans)


def decls_of(mode, ff):
    """{(slot, name): [byte start]} of the declarations of the kinds of the study."""
    out = collections.defaultdict(list)
    for d in ff.decls:
        if mode == "godot":
            if d.extra.get("cpp_kind") == "param" and d.exempt is None and not d.extra.get("proto"):
                out[("param", d.name)].append(d.start)
        else:
            if d.kind == "method":
                slot = "method" if d.exempt is None else ("local_function" if d.exempt == "local_function" else None)
            elif d.kind in CS_FIELDS and d.exempt is None:
                slot = d.kind
            else:
                slot = None
            if slot:
                out[(slot, d.name)].append(d.start)
    return out


def index_of(mode, ff, decls, cap):
    """Names per (slot, unit label): over every unit that holds the declaration, and over the units that the
    benchmark accepts at the cap (6 to cap lines, no parse error inside; class units up to 60 lines for the field
    kinds of .NET)."""
    S = base._S
    every, ok = collections.defaultdict(set), collections.defaultdict(set)
    for (slot, name), poss in decls.items():
        pool, hi = (ff.units_s2, 60) if (mode == "dotnet" and slot in CS_FIELDS) else (ff.units, cap)
        for pos in poss:
            u = smallest_unit(pool, S["facts"].line_of(ff.line_starts, pos))
            if u is None:
                continue
            every[(slot, u.label)].add(name)
            if accepted(ff, u, hi):
                ok[(slot, u.label)].add(name)
    return every, ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pairs_tsv")
    ap.add_argument("repo")
    ap.add_argument("mode", choices=["godot", "dotnet"])
    ap.add_argument("lang", choices=["cpp", "csharp"])
    ap.add_argument("out")
    ap.add_argument("--curation", required=True)
    a = ap.parse_args()
    base._init(os.path.abspath(a.curation), a.mode)
    S = base._S
    rows = list(csv.DictReader(open(a.pairs_tsv, encoding="utf-8"), delimiter="\t"))
    full = {}
    cache = {}
    idx = {}

    def parsed(rev, path):
        key = (rev, path)
        if key in cache:
            return cache[key]
        content = show(a.repo, rev, path)
        if content is None:
            cache[key] = None
            return None
        if a.mode == "godot":
            ff = S["lang_ts"].extract("cpp", path, content, S["ts"])
        else:
            ff = S["F"].extract_s2("csharp", path, content, S["ts"], collections.Counter())
        cache[key] = (ff, decls_of(a.mode, ff))
        return cache[key]

    def index(rev, path, cap):
        k = (rev, path, cap)
        if k not in idx:
            ff, d = parsed(rev, path)
            idx[k] = index_of(a.mode, ff, d, cap)
        return idx[k]

    out_rows = []
    for r in rows:
        sha = full.setdefault(r["sha"], subprocess.run(["git", "-C", a.repo, "rev-parse", r["sha"]],
                                                      capture_output=True, text=True).stdout.strip())
        par = subprocess.run(["git", "-C", a.repo, "rev-parse", sha + "^"], capture_output=True, text=True)
        res = dict(r, parent_ok=int(par.returncode == 0), old_decl="", new_decl="", unit40="", unit60="",
                   unit_label="", confirmed40=0, confirmed60=0)
        if par.returncode == 0:
            pr = par.stdout.strip()
            before, after = parsed(pr, r["file"]), parsed(sha, r["file"])
            if before and after:
                bd, ad = before[1], after[1]
                res["old_decl"] = ",".join(sorted({s for (s, n) in bd if n == r["old"]}))
                res["new_decl"] = ",".join(sorted({s for (s, n) in ad if n == r["new"]}))
                for cap in CAPS:
                    ev_b, ok_b = index(pr, r["file"], cap)
                    ev_a, ok_a = index(sha, r["file"], cap)
                    for (slot, lab), names in ok_b.items():
                        k = (slot, lab)
                        # same slot and unit on both sides; the old name leaves the unit, the new name enters it
                        if (r["old"] in names and r["old"] not in ev_a.get(k, ())
                                and r["new"] in ok_a.get(k, ()) and r["new"] not in ev_b.get(k, ())):
                            res[f"confirmed{cap}"] = 1
                            res["unit_label"] = lab
        out_rows.append(res)

    cols = ["sha", "day", "bin", "bulk", "kind", "subkind", "file", "old", "new", "parent_ok", "old_decl", "new_decl",
            "unit_label", "unit40", "unit60", "confirmed40", "confirmed60", "author", "subject"]
    with open(a.out + "_decl.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for x in out_rows:
            w.writerow([x.get(c, "") for c in cols])

    def agg(sel, cap):
        ok = [x for x in sel if x[f"confirmed{cap}"]]
        tasks = {(x["sha"], x["file"], x["unit_label"], x["old"], x["new"]) for x in ok}
        return {"pairs": len(sel), "decl_confirmed": len(ok), "tasks": len(tasks),
                "files": len({x["file"] for x in ok}), "commits": len({x["sha"] for x in ok}),
                "unique_renames": len({(x["old"], x["new"]) for x in ok})}

    summary = {"pairs_tsv": os.path.basename(a.pairs_tsv), "by_bin_bulk": {}, "by_bin_subkind": {}}
    for cap in CAPS:
        for b in sorted({x["bin"] for x in out_rows}):
            for flag in ("0", "1"):
                sel = [x for x in out_rows if x["bin"] == b and x["bulk"] == flag]
                if sel:
                    summary["by_bin_bulk"][f"unit{cap}|{b}|{'bulk' if flag == '1' else 'single'}"] = agg(sel, cap)
            for sk in sorted({x["subkind"] for x in out_rows if x["bin"] == b}):
                summary["by_bin_subkind"][f"unit{cap}|{b}|{sk}"] = agg(
                    [x for x in out_rows if x["bin"] == b and x["subkind"] == sk], cap)
    json.dump(summary, open(a.out + "_decl_summary.json", "w"), indent=1)
    for k, v in summary["by_bin_bulk"].items():
        print(k, v)


if __name__ == "__main__":
    main()
