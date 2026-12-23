#!/usr/bin/env python3
"""Build the B6 pool of one pair of Study 3 from the candidates of the scan (s3_b6_scan.py) and the checkers.

For every candidate unit of the scan the builder reads the unit from a checkout of the repository at the pin, runs the
checker of the rule (s3_rules.py) on the unit, and keeps the unit as a task only when

  * the unit lies in the scope of the pair (Odoo: source only, D31) and in the 6-to-60-line window of the scan;
  * it has exactly one violation of the rule of its stratum outside the signature (D44), found by the scan and by the
    checker, on the same line;
  * for O2, no hit carries a `pylint: disable` comment (D31);
  * for Python, the unit is a function or method, not a class (D47 option A; HYPOTHESES Section 1.3 "a unit is a
    function or method");
  * it parses (Python: ast; C++: the checker reports no parse error).

Every other candidate is written to the drop list with a reason code. Nothing of the repository code is written: the
pool holds paths, line numbers and the SHA-256 of the unit text.

  python3 -I s3_build_b6.py --pair godot --hits godot_b6_hits.tsv --root <checkout at the pin> --out-dir out/ \
          [--expect-commit <sha>] [--unit 60] [--curation DIR] [--select]

The pools are written to <out-dir>/<pair>-b6_pool.tsv (columns path, unit_index, stratum, ...), the drop list to
<pair>-b6_dropped.tsv and the counts to <pair>-b6_build.json. With --select the selection of s3_select.py is run on
the pool.
"""
import argparse
import collections
import csv
import gzip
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
import s3_rules as R  # noqa: E402
import s3_select as S  # noqa: E402

PAIRS = {
    "godot": {"repo": "godot", "rules": ("G1", "G6"), "scope": None},
    "mozilla": {"repo": "firefox", "rules": ("M2",), "scope": None},
    "odoo": {"repo": "odoo", "rules": ("O1", "O2"), "scope": "src"},
    "django": {"repo": "django", "rules": ("J2", "J3"), "scope": None},
}


def read_hits(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def head_commit(root):
    """The commit of the checkout: HEAD, or FETCH_HEAD for a checkout made with `git fetch <sha>` and `git checkout
    FETCH_HEAD -- <paths>`. None when the directory is not a git repository."""
    for ref in ("HEAD", "FETCH_HEAD"):
        try:
            return subprocess.run(["git", "-C", root, "rev-parse", "--verify", ref], capture_output=True, text=True,
                                  check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            continue
    return None


def pinned_commit(pins_path, repo_id):
    with open(pins_path, encoding="utf-8") as fh:
        for r in json.load(fh)["repos"]:
            if r["id"] == repo_id:
                return r["pinned_commit"]
    raise SystemExit("repository %r is not in %s" % (repo_id, pins_path))


def unit_text(lines, start, end):
    return "\n".join(lines[start - 1:end]) + "\n"


def build(pair, hits, root, unit="60"):
    cfg = PAIRS[pair]
    ks, ke = "unit%s_start" % unit, "unit%s_end" % unit
    cache = {}
    units = collections.OrderedDict()
    for r in hits:
        if r["rule"] not in cfg["rules"] or r[ks] == "0":
            continue
        if cfg["scope"] and r["scope"] != cfg["scope"]:
            continue
        units.setdefault((r["rule"], r["path"], int(r[ks]), int(r[ke])), []).append(r)
    pool, dropped = [], []
    counts = collections.defaultdict(collections.Counter)

    def drop(rule, key, reason, note=""):
        counts[rule][reason] += 1
        dropped.append([rule, key[1], key[2], key[3], reason, note])

    for key, hs in units.items():
        rule, path, start, end = key
        counts[rule]["units_in_scan"] += 1
        body = [h for h in hs if "sig" not in h["flag"]]
        if any(h["flag"] == "disabled" for h in hs):
            drop(rule, key, "pylint_disabled")
            continue
        if not body:
            drop(rule, key, "signature_only")
            continue
        if len(body) > 1:
            drop(rule, key, "several_hits", str(len(body)))
            continue
        fp = os.path.join(root, path)
        if not os.path.exists(fp):
            drop(rule, key, "missing_file")
            continue
        if fp not in cache:
            with open(fp, encoding="utf-8", errors="replace") as fh:       # as the checks against the scan (real_check.py)
                cache[fp] = fh.read().split("\n")
        text = unit_text(cache[fp], start, end)
        lang = R.RULE_LANG[rule]
        if R.parse_errors(lang, text):
            drop(rule, key, "parse_error")
            continue
        if lang == "python":
            kind = R.python_unit_kind(text)
            if kind != "function":
                drop(rule, key, "not_a_function_unit", kind)
                continue
        found = R.violations(rule, text)
        if any(v.suppressed for v in found):
            drop(rule, key, "pylint_disabled")
            continue
        if len(found) != 1:
            drop(rule, key, "checker_count", str(len(found)))
            continue
        line = start - 1 + found[0].line
        if line != int(body[0]["line"]):
            drop(rule, key, "checker_line", "%d vs %s" % (line, body[0]["line"]))
            continue
        pool.append({"path": path, "unit_index": start, "stratum": rule, "end": end, "hit_line": line,
                     "hit_sub": found[0].sub, "scope": body[0]["scope"], "unit_lines": end - start + 1,
                     "unit_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()})
        counts[rule]["kept"] += 1
    return pool, dropped, counts


def cap_count(pool, cap=3):
    per = collections.Counter()
    n = 0
    for u in sorted(pool, key=lambda u: (u["path"], u["unit_index"])):
        if per[u["path"]] < cap:
            per[u["path"]] += 1
            n += 1
    return n


def write(out_dir, pair, pool, dropped, counts, meta):
    os.makedirs(out_dir, exist_ok=True)
    cols = ["path", "unit_index", "stratum", "end", "hit_line", "hit_sub", "scope", "unit_lines", "unit_sha256"]
    pp = os.path.join(out_dir, "%s-b6_pool.tsv" % pair)
    with open(pp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for u in sorted(pool, key=lambda u: (u["stratum"], u["path"], u["unit_index"])):
            w.writerow([u[c] for c in cols])
    dp = os.path.join(out_dir, "%s-b6_dropped.tsv" % pair)
    with open(dp, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["rule", "path", "start", "end", "reason", "note"])
        w.writerows(dropped)
    summary = dict(meta)
    summary["by_rule"] = {r: dict(c) for r, c in sorted(counts.items())}
    summary["tasks_at_cap3"] = {r: cap_count([u for u in pool if u["stratum"] == r]) for r in sorted(counts)}
    summary["tasks_at_cap3"]["pair"] = cap_count(pool)
    sp = os.path.join(out_dir, "%s-b6_build.json" % pair)
    with open(sp, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return pp, dp, sp, summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", required=True, choices=sorted(PAIRS))
    ap.add_argument("--hits", required=True)
    ap.add_argument("--root", required=True, help="checkout of the repository at the pinned commit")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--unit", default="60", choices=["40", "60"])
    ap.add_argument("--expect-commit", help="the pinned commit; the checkout must be at it when it is a git repository")
    ap.add_argument("--pins", help="study3_pins.json: the pinned commit of the pair's repository is taken from it")
    ap.add_argument("--curation")
    ap.add_argument("--exemptions")
    ap.add_argument("--select", action="store_true")
    a = ap.parse_args(argv)
    R.configure(a.curation, a.exemptions)
    head = head_commit(a.root)
    if a.pins:
        a.expect_commit = pinned_commit(a.pins, PAIRS[a.pair]["repo"])
    if a.expect_commit and head != a.expect_commit:
        print("error: the checkout %s is at %s, not at the pin %s" % (a.root, head, a.expect_commit), file=sys.stderr)
        return 2
    pool, dropped, counts = build(a.pair, read_hits(a.hits), a.root, a.unit)
    meta = {"pair": a.pair, "unit_window": int(a.unit), "root_head": head, "expect_commit": a.expect_commit,
            "hits_file": os.path.basename(a.hits), "python": sys.version.split()[0]}
    pp, dp, sp, summary = write(a.out_dir, a.pair, pool, dropped, counts, meta)
    for rule, c in sorted(counts.items()):
        print("%s %s tasks at cap 3: %d" % (rule, dict(c), summary["tasks_at_cap3"][rule]))
    print("pair %s: %d units kept, %d at cap 3; wrote %s, %s, %s" % (a.pair, len(pool), summary["tasks_at_cap3"]["pair"],
                                                                      pp, dp, sp))
    if a.select:
        S.configure(a.curation)
        extra, units = S.load_pool(pp)
        selected, report = S.select(units, "%s-b6" % a.pair)
        sel, rep = S.write_outputs(a.out_dir, "%s-b6" % a.pair, extra, selected, report)
        for side in S.SIDES:
            r = report["sides"][side]
            print("%s %-4s selected %3d  cap %d  %s" % (a.pair, side, r["selected"], r["cap_used"], r["selected_by_stratum"]))
        print("mode %s; wrote %s, %s" % (report["mode"], sel, rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
