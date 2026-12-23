#!/usr/bin/env python3
"""Compare s3_rules.py with the candidates of the B6 scan (s3_b6_scan.py) on real code.

  sample   choose units from a hits file of the scan and write the paths of their files (one per line)
  compare  for each chosen unit, cut the unit out of the checked-out file and run the checker on it

The files are read from a directory that mirrors the repository at the pinned commit (--root). Nothing is written to
the repository. The code of the repositories is not stored with the study files: fetch it with git at the pin.

  python3 -I real_check.py sample  --hits godot_b6_hits.tsv --rule G6 --n 30 > paths_g6.txt
  python3 -I real_check.py compare --hits godot_b6_hits.tsv --root <checkout> --rule G6 --n 30 [--out cases.tsv]
"""
import argparse
import collections
import gzip
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import s3_rules as R  # noqa: E402


def read_hits(path):
    op = gzip.open if path.endswith(".gz") else open
    rows = []
    with op(path, "rt", encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            if len(f) < len(head):
                f += [""] * (len(head) - len(f))
            r = dict(zip(head, f))
            for k in ("line", "unit40_start", "unit40_end", "unit60_start", "unit60_end"):
                r[k] = int(r[k])
            rows.append(r)
    return rows


def choose(rows, rule, n, cap="60"):
    """Units (path, start, end) that hold a hit of the rule, in a fixed pseudo-random order, at most n."""
    units = collections.OrderedDict()
    for r in rows:
        if r["rule"] != rule or r["unit" + cap + "_start"] <= 0:
            continue
        units.setdefault((r["path"], r["unit" + cap + "_start"], r["unit" + cap + "_end"]), []).append(r)
    keys = sorted(units, key=lambda k: hashlib.sha256(f"{k[0]}:{k[1]}".encode()).hexdigest())
    return [(k, units[k]) for k in keys[:n]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["sample", "compare"])
    ap.add_argument("--hits", required=True)
    ap.add_argument("--rule", required=True)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--root")
    ap.add_argument("--out")
    ap.add_argument("--curation")
    ap.add_argument("--exemptions")
    a = ap.parse_args()
    rows = read_hits(a.hits)
    picked = choose(rows, a.rule, a.n)
    if a.cmd == "sample":
        for p in sorted({k[0] for k, _ in picked}):
            print(p)
        return
    R.configure(a.curation, a.exemptions)
    agree = collections.Counter()
    subs = collections.Counter()
    out = []
    for (path, s, e), hits in picked:
        fp = os.path.join(a.root, path)
        if not os.path.exists(fp):
            agree["missing_file"] += 1
            continue
        with open(fp, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        unit = "\n".join(lines[s - 1:e])
        n_scan_body = sum(1 for r in rows if r["path"] == path and r["rule"] == a.rule and s <= r["line"] <= e
                          and "sig" not in r["flag"])
        try:
            vs = R.violations(a.rule, unit)
            err = R.parse_errors(R.RULE_LANG[a.rule], unit)
        except Exception as ex:                     # a unit that the checker cannot read is a finding
            agree["exception"] += 1
            out.append((path, s, e, n_scan_body, -1, "exception", type(ex).__name__ + ":" + str(ex)[:60]))
            continue
        for v in vs:
            subs[v.sub] += 1
        lines_scan = sorted(r["line"] - s + 1 for r in rows if r["path"] == path and r["rule"] == a.rule
                            and s <= r["line"] <= e and "sig" not in r["flag"])
        lines_chk = sorted(v.line for v in vs)
        if a.rule == "O1":
            kind = "n/a"
            agree["o1_scan_hits"] += n_scan_body
            agree["o1_checker_violations"] += len(vs)
        else:
            kind = "equal" if lines_scan == lines_chk else ("fewer" if len(lines_chk) < len(lines_scan) else "more")
            agree[kind] += 1
        if err:
            agree["parse_error"] += 1
        out.append((path, s, e, n_scan_body, len(vs), kind, err or ""))
    print(a.rule, "units", len(picked), dict(agree), "subs", dict(subs))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write("path\tstart\tend\tscan_hits\tchecker_violations\tcompare\tnote\n")
            for r in out:
                fh.write("\t".join(str(x) for x in r) + "\n")
    bad = [r for r in out if r[5] in ("fewer", "more", "exception")]
    for r in bad[:15]:
        print("  differs:", r)


if __name__ == "__main__":
    main()
