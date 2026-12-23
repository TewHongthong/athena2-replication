#!/usr/bin/env python3
"""Build the B4 pool of Godot (real renames by developers and by a tool) for Study 3.

B4 tasks are renames that were made after the cutoff: a commit adds the prefix p_ or r_ to a parameter name, or changes
p_ to r_. The task shows the unit as it was before the commit; the name that the commit gave to the parameter is kept
for H4-S3 and for exact_match. The candidates come from b4_prefilter.py (pairs of an old and a new name per commit and
file, by the pair file of b4_rebin.py / the list of b4_decl_check.py). This builder reads the history of the repository
(a clone that holds the commits and the pinned commit) and decides again, for every pair, with the checks of
b4_decl_check.py:

  * parent      the commit has a first parent, and the file exists before and after the commit;
  * unit        the old name is declared as a parameter of a function with a body in a unit of the benchmark before the
                commit (6 to --cap lines, default 40 as in D26; no parse error inside; the smallest unit that holds
                the declaration), and is not declared in any unit of the same label after it;
  * after       the new name is declared as a parameter in a unit of the same label after the commit, and not before;
                every label for which this holds gives a unit (a pair of names can be renamed in several functions of
                a file); a label that two units before the commit share (overloads) cannot be told apart after the
                commit and is dropped as ambiguous;
  * one unit    the task is that unit as it was before the commit; when the same unit holds several renames of the
                commit, --multi first (default, D33 and D49 option A) keeps the unit with its first renamed parameter
                (in the order of the declarations) as the target, and --multi one drops the unit (D49 option B);
  * duplicate   a unit whose text (white space collapsed) and target name equal those of an earlier unit is dropped;
  * key         two tasks with the same path and first line (the same function renamed in two commits) cannot both be
                in the pool, because the selection identifies a unit by path and first line: the commit of a developer
                stays, and otherwise the earlier commit.

The kind (stratum) is taken from the prefix of the developer's new name: p_ is input_parameter, r_ is output_parameter
(HYPOTHESES_v2_study3 Section 2). The origin is "tool" for the commits named by --tool-shas (the clang-tidy sweep) and
"developer" for the others.

Nothing of the repository code is written. The pool holds paths, lines, names, the commit and its parent, and the
SHA-256 of the unit text before the commit.

  python3 -I s3_build_b4.py --decl godot_b4_d13_decl.tsv --repo godot_hist --out-dir out/ --pins study3_pins.json \
          [--curation DIR] [--cap 40|60] [--multi first|one] [--tool-shas a3088fecf1] [--select]

Outputs: godot-b4_pool.tsv, godot-b4_dropped.tsv, godot-b4_build.json; with --select also godot-b4_selection.tsv and
godot-b4_selection_report.json.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for cand in (os.path.join(HERE, "..", "s3_checkers"), os.path.join(HERE, "s3_checkers")):
    if os.path.exists(os.path.join(cand, "s3_rules.py")):
        sys.path.insert(0, os.path.abspath(cand))
        break
import s3_build_b5 as B5  # noqa: E402  (extractors of the curation package)
import s3_build_b6 as B6  # noqa: E402  (pin file, cap count)
import s3_rules as R  # noqa: E402
import s3_select as S  # noqa: E402

PAIR = "godot"
REPO_ID = "godot"
UNIT_LO = 6
STRATA = {"p_": "input_parameter", "r_": "output_parameter"}
TOOL_SHAS = ("a3088fecf1",)
CHANGE = {"param_prefix_added:p_": "added_p", "param_prefix_added:r_": "added_r", "p_to_r_prefix": "p_to_r"}


# ------------------------------------------------------------------------------------------------------------ git

def git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True)


def show(repo, rev, path):
    p = git(repo, "show", "%s:%s" % (rev, path))
    return p.stdout if p.returncode == 0 else None


def rev_parse(repo, rev):
    p = git(repo, "rev-parse", "--verify", "--quiet", rev)
    return p.stdout.decode().strip() if p.returncode == 0 else None


def check_history(repo, pin, shas):
    """The repository holds the pinned commit and every commit of the pool is one of its ancestors."""
    if git(repo, "cat-file", "-e", pin + "^{commit}").returncode != 0:
        return "the history clone %s does not hold the pinned commit %s" % (repo, pin)
    for sha in sorted(shas):
        if git(repo, "merge-base", "--is-ancestor", sha, pin).returncode != 0:
            return "commit %s is not an ancestor of the pinned commit %s" % (sha, pin)
    return None


# ------------------------------------------------------------------------------------------------------ one file

class Version:
    """One version of a file: the units of the benchmark and the parameters declared in them."""

    def __init__(self, path, content, cap):
        B5.Ex.load()
        ex = B5.Ex
        self.content = content
        self.ff = ex.lang_ts.extract("cpp", path, content, ex.ts)
        ff = self.ff
        decls = collections.defaultdict(list)                     # name -> [byte position]
        for d in ff.decls:
            if d.extra.get("cpp_kind") == "param" and d.exempt is None and not d.extra.get("proto"):
                decls[d.name].append(d.start)
        self.units = []
        for u in ff.units:
            n = u.end_line - u.start_line + 1
            a, b = ex.curate.unit_range(ff, u)
            ok = UNIT_LO <= n <= cap and not any(x < b and y > a for x, y in ff.error_spans)
            self.units.append({"u": u, "label": u.label, "a": a, "b": b, "ok": ok, "names": {}, "any": set()})
        self.every = collections.defaultdict(set)                  # label -> names in any unit with that label
        self.ok = collections.defaultdict(set)                     # label -> names in an accepted unit
        for name, poss in decls.items():
            for pos in poss:
                line0 = ex.facts.line_of(ff.line_starts, pos)
                best = None
                for e in self.units:
                    u = e["u"]
                    if u.start_line <= line0 <= u.end_line and (
                            best is None or u.end_line - u.start_line < best["u"].end_line - best["u"].start_line):
                        best = e
                if best is None:
                    continue
                self.every[best["label"]].add(name)
                best["names"].setdefault(name, []).append(pos)
                if best["ok"]:
                    self.ok[best["label"]].add(name)

    def units_with(self, label, name):
        """The accepted units with this label that declare the parameter."""
        return [e for e in self.units if e["ok"] and e["label"] == label and name in e["names"]]


def unit_lines(content, e):
    text = content.decode("utf-8", errors="replace")
    lines = text.split("\n")
    start, end = e["u"].start_line + 1, e["u"].end_line + 1
    return "\n".join(lines[start - 1:end]) + "\n", start, end


# --------------------------------------------------------------------------------------------------- the build

def read_decl(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def build(rows, repo, cap=40, multi="first", tool_shas=TOOL_SHAS):
    B5.Ex.load()
    counts = collections.Counter()
    dropped = []
    cache = {}
    full = {}

    def version(rev, path):
        k = (rev, path)
        if k not in cache:
            content = show(repo, rev, path)
            cache[k] = Version(path, content, cap) if content is not None else None
        return cache[k]

    confirmed = []                       # (row, [labels], parent, full sha, before Version)
    for r in rows:
        counts["pairs"] += 1
        sha = full.setdefault(r["sha"], rev_parse(repo, r["sha"]))
        par = rev_parse(repo, r["sha"] + "^") if sha else None
        recorded = r.get("confirmed%d" % cap, "")
        if not sha or not par:
            if recorded == "1":
                counts["recorded_but_not_recomputed"] += 1
            continue
        before, after = version(par, r["file"]), version(sha, r["file"])
        if before is None or after is None:
            if recorded == "1":
                counts["recorded_but_not_recomputed"] += 1
            continue
        match = []
        for lab, names in before.ok.items():
            if r["old"] in names and r["old"] not in after.every.get(lab, ()) \
                    and r["new"] in after.ok.get(lab, ()) and r["new"] not in before.every.get(lab, ()):
                match.append(lab)
        if match:
            counts["confirmed_recomputed"] += 1
        if (recorded == "1") != bool(match):
            counts["disagree_with_recorded"] += 1
        if not match:
            continue
        if len(match) > 1:
            counts["pairs_with_several_labels"] += 1
        confirmed.append((r, match, par, sha, before))

    groups = collections.OrderedDict()   # (sha, path, unit first line) -> {"unit": e, "before": Version, "renames": []}
    for r, labels, par, sha, before in confirmed:
        for lab in labels:
            units = before.units_with(lab, r["old"])
            if len(units) != 1:
                counts["ambiguous_unit"] += len(units)
                dropped.append([r["sha"], r["file"], r["old"], r["new"], "ambiguous_unit",
                                "%d units with the label %s" % (len(units), lab)])
                continue
            e = units[0]
            key = (sha, r["file"], e["u"].start_line)
            g = groups.setdefault(key, {"unit": e, "before": before, "par": par, "renames": []})
            g["renames"].append((min(e["names"][r["old"]]), r))
    counts["units_with_a_confirmed_rename"] = len(groups)
    counts["renames_in_units"] = sum(len(g["renames"]) for g in groups.values())

    pool, seen_text, seen_key = [], {}, {}
    for (sha, path, _), g in groups.items():
        renames = sorted(g["renames"], key=lambda x: (x[0], x[1]["old"]))
        if multi == "one" and len(renames) > 1:
            counts["several_renames"] += 1
            for _, r in renames:
                dropped.append([r["sha"], path, r["old"], r["new"], "several_renames", "%d renames" % len(renames)])
            continue
        pos, r = renames[0]
        stratum = STRATA.get(r["new"][:2])
        if stratum is None:
            counts["other_prefix"] += 1
            dropped.append([r["sha"], path, r["old"], r["new"], "other_prefix", ""])
            continue
        text, start, end = unit_lines(g["before"].content, g["unit"])
        ex = B5.Ex
        target_line = ex.facts.line_of(g["before"].ff.line_starts, pos) + 1
        norm = " ".join(text.split())
        tkey = (norm, r["old"])
        if tkey in seen_text:
            counts["duplicate_unit"] += 1
            dropped.append([r["sha"], path, r["old"], r["new"], "duplicate_unit", "same as %s" % seen_text[tkey]])
            continue
        task = {"path": path, "unit_index": start, "stratum": stratum, "end": end, "unit_kind": "function",
                "target_line": target_line, "target_name": r["old"], "developer_name": r["new"],
                "change": CHANGE.get(r["subkind"], r["subkind"]), "commit": sha, "parent": g["par"], "day": r["day"],
                "origin": "tool" if any(sha.startswith(t) for t in tool_shas) else "developer", "label": g["unit"]["label"],
                "n_renames": len(renames), "unit_lines": end - start + 1,
                "unit_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
        pool.append(task)
        seen_text[tkey] = "%s:%d" % (path, start)
    # the selection identifies a unit by path and first line; the commit of a developer is kept before the commit of a
    # tool, and otherwise the earlier commit
    pool.sort(key=lambda t: (t["origin"] != "developer", t["day"], t["commit"], t["path"], t["unit_index"]))
    out, keyed = [], {}
    for t in pool:
        k = (t["path"], t["unit_index"])
        if k in keyed:
            counts["same_path_and_line"] += 1
            dropped.append([t["commit"], t["path"], t["target_name"], t["developer_name"], "same_path_and_line",
                            "kept: commit %s" % keyed[k]])
            continue
        keyed[k] = t["commit"][:12]
        out.append(t)
    counts["tasks"] = len(out)
    return out, dropped, counts


COLS = ["path", "unit_index", "stratum", "end", "unit_kind", "target_line", "target_name", "developer_name", "change",
        "commit", "parent", "day", "origin", "label", "n_renames", "unit_lines", "unit_sha256"]


def write(out_dir, pool, dropped, counts, meta):
    os.makedirs(out_dir, exist_ok=True)
    pp = os.path.join(out_dir, "godot-b4_pool.tsv")
    with open(pp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(COLS)
        for u in sorted(pool, key=lambda u: (u["stratum"], u["path"], u["unit_index"])):
            w.writerow([u[c] for c in COLS])
    dp = os.path.join(out_dir, "godot-b4_dropped.tsv")
    with open(dp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["commit", "path", "old_name", "new_name", "reason", "note"])
        w.writerows(sorted(dropped, key=lambda d: (d[0], d[1], d[2])))
    summary = dict(meta)
    summary["counts"] = dict(counts)
    summary["tasks_at_cap3"] = B6.cap_count(pool)
    summary["by_stratum"] = dict(collections.Counter(u["stratum"] for u in pool))
    summary["by_origin"] = dict(collections.Counter(u["origin"] for u in pool))
    summary["by_stratum_origin"] = {"%s|%s" % k: v for k, v in sorted(collections.Counter(
        (u["stratum"], u["origin"]) for u in pool).items())}
    summary["by_commit"] = {k[:12]: v for k, v in sorted(collections.Counter(u["commit"] for u in pool).items())}
    summary["by_change"] = dict(collections.Counter(u["change"] for u in pool))
    summary["n_renames_in_unit"] = dict(sorted(collections.Counter(u["n_renames"] for u in pool).items()))
    summary["tasks_at_cap3_each_origin_alone"] = {o: B6.cap_count([u for u in pool if u["origin"] == o])
                                               for o in sorted({u["origin"] for u in pool})}
    summary["files"] = len({u["path"] for u in pool})
    sp = os.path.join(out_dir, "godot-b4_build.json")
    with open(sp, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return pp, dp, sp, summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--decl", required=True, help="godot_b4_d13_decl.tsv (or the pair file of b4_rebin.py)")
    ap.add_argument("--repo", required=True, help="clone of godot that holds the commits and the pinned commit")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--pins", help="study3_pins.json; the pinned commit of godot is taken from it")
    ap.add_argument("--expect-commit")
    ap.add_argument("--curation")
    ap.add_argument("--cap", type=int, choices=[40, 60], default=40, help="longest unit, in lines (D26: 40)")
    ap.add_argument("--multi", choices=["first", "one"], default="first",
                    help="first: a unit with several renames is one task, the target is its first renamed parameter "
                         "(D33, D49 A); one: only units with exactly one rename (D49 B)")
    ap.add_argument("--tool-shas", default=",".join(TOOL_SHAS), help="comma list of commit prefixes that are tool sweeps")
    ap.add_argument("--select", action="store_true")
    a = ap.parse_args(argv)
    R.configure(a.curation)
    pin = B6.pinned_commit(a.pins, REPO_ID) if a.pins else a.expect_commit
    rows = read_decl(a.decl)
    full = {rev_parse(a.repo, r["sha"]) for r in rows}
    if None in full:
        print("error: a commit of %s is not in the history clone %s" % (os.path.basename(a.decl), a.repo), file=sys.stderr)
        return 2
    if pin:
        err = check_history(a.repo, pin, {rev_parse(a.repo, r["sha"]) for r in rows})
        if err:
            print("error: " + err, file=sys.stderr)
            return 2
    tools = tuple(t for t in a.tool_shas.split(",") if t)
    pool, dropped, counts = build(rows, a.repo, a.cap, a.multi, tools)
    meta = {"pair": "godot-b4", "cap": a.cap, "multi": a.multi, "pinned_commit": pin, "decl_file": os.path.basename(a.decl),
            "tool_shas": list(tools), "python": sys.version.split()[0]}
    pp, dp, sp, summary = write(a.out_dir, pool, dropped, counts, meta)
    print("pairs %d, recomputed as confirmed %d, recorded-but-different %d" % (
        counts["pairs"], counts["confirmed_recomputed"], counts["disagree_with_recorded"]))
    print("units %d (renames %d); tasks %d, at cap 3 %d; by stratum %s; by origin %s" % (
        counts["units_with_a_confirmed_rename"], counts["renames_in_units"], counts["tasks"], summary["tasks_at_cap3"],
        summary["by_stratum"], summary["by_origin"]))
    if a.select:
        S.configure(a.curation)
        extra, units = S.load_pool(pp)
        selected, report = S.select(units, "godot-b4")
        sel, rep = S.write_outputs(a.out_dir, "godot-b4", extra, selected, report)
        for side in S.SIDES:
            r = report["sides"][side]
            print("godot-b4 %-4s selected %3d  cap %d  %s" % (side, r["selected"], r["cap_used"], r["selected_by_stratum"]))
        print("mode %s; wrote %s, %s" % (report["mode"], sel, rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
