#!/usr/bin/env python3
"""Age of the code of the B5 and B6 tasks of Study 3 (HYPOTHESES_v2_study3 Sections 1.4 and 5; addendum S3-A1).

  python3 -I age_of_code_s3.py --repo CLONE --pin SHA --out OUT.tsv SELECTION.tsv [...]

CLONE holds the full history up to the pin (git fetch --filter=blob:none origin <pin>); the versions of the files are
fetched when missing. For every task: git blame -w at the pin over the lines of the unit. Written per task: the day (UTC,
committer date) of the last change of the violating line and of the last changed line of the unit, and whether each is on
or after the cutoff of Studies 1 and 2 (2026-06-01). No code is written. The text of every unit is checked against the
SHA-256 of the selection table."""
import argparse, csv, datetime, hashlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
CUTOFF = "2026-06-01"

def git(repo, *a, inp=None):
    r = subprocess.run(["git", "-C", repo, *a], input=inp, capture_output=True)
    if r.returncode:
        sys.exit("git %s: %s" % (a[0], r.stderr.decode()[:400]))
    return r.stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--pin", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("selection", nargs="+")
    a = ap.parse_args()
    rows = [r for p in a.selection for r in csv.DictReader(open(p, encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)]
    if git(a.repo, "rev-parse", "--is-shallow-repository").strip() == b"true":
        sys.exit("the clone is shallow; the age of older code would be wrong")
    paths = sorted({r["path"] for r in rows})
    raw = git(a.repo, "log", "--format=", "--raw", "--no-abbrev", "--no-renames", "-m", a.pin, "--", *paths).decode("utf-8", "replace")
    oids = {o for line in raw.splitlines() if line.startswith(":") for o in line.split()[2:4] if set(o) != {"0"}}
    have = git(a.repo, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").decode().split()
    need = sorted(oids - set(have))
    for i in range(0, len(need), 5000):
        git(a.repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags", "--no-write-fetch-head",
            "--filter=blob:none", "--stdin", "origin", inp="\n".join(need[i:i + 5000]).encode())
    print("files %d, versions %d, fetched %d" % (len(paths), len(oids), len(need)), flush=True)

    def one(r):
        s, e = int(r["unit_index"]), int(r["end"])
        t = int(r.get("target_line") or r.get("hit_line"))
        text = git(a.repo, "show", "%s:%s" % (a.pin, r["path"])).decode("utf-8", "replace").replace("\r\n", "\n").split("\n")
        unit = "\n".join(text[s - 1:e])
        same = r["unit_sha256"] in {hashlib.sha256(u.encode()).hexdigest() for u in (unit, unit + "\n")}
        when, line = {}, None
        for x in git(a.repo, "blame", "-w", "--line-porcelain", "-L", "%d,%d" % (s, e), a.pin, "--", r["path"]).decode("utf-8", "replace").split("\n"):
            f = x.split(" ")
            if len(f) >= 3 and len(f[0]) == 40 and f[2].isdigit():
                line = int(f[2])
            elif x.startswith("committer-time "):
                when[line] = datetime.datetime.fromtimestamp(int(f[1]), datetime.timezone.utc).strftime("%Y-%m-%d")
        if len(when) != e - s + 1 or t not in when:
            sys.exit("blame of %s:%d-%d is incomplete" % (r["path"], s, e))
        last = max(when.values())
        return [r["pair"], r["side"], r["rank"], r["stratum"], when[t], last,
                "after" if when[t] >= CUTOFF else "before", "after" if last >= CUTOFF else "before", "yes" if same else "NO"]
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, rows))
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("pair\tside\trank\tstratum\tline_day\tunit_day\tline_vs_cutoff\tunit_vs_cutoff\tunit_text_ok\n")
        fh.writelines("\t".join(x) + "\n" for x in out)
    print("tasks %d, unit text not equal %d" % (len(out), sum(x[-1] == "NO" for x in out)))
main()
