#!/usr/bin/env python3
"""Export the code of the Study 3 tasks into the benchmark folders that athena3.py reads.

The selection files of the builders (s3_select.py) hold paths, line numbers and hashes, and no code. This tool cuts
every unit out of the pinned repositories and writes, for each pair, <out-dir>/<pair>/tasks.jsonl (one task per line,
with the text of the unit) and <out-dir>/<pair>/manifest.json. The text of a unit is checked against the unit_sha256
of its selection row; one mismatch stops the export. The output holds code of the repositories: it is for local runs
and is neither committed nor distributed (study3_pins.json, "distribute").

  python3 -I s3_export_bench.py export --build-dir DIR --pins study3_pins.json --sources SRC --out-dir BENCH [--pairs a,b] [--fetch]
  python3 -I s3_export_bench.py fetch  --build-dir DIR --pins study3_pins.json --sources SRC [--pairs a,b]

DIR holds out_b4/, out_b5/ and out_b6/ with <pair>_selection.tsv. SRC holds one folder per repository id of the pins
file (a git repository that contains the pinned commit; for B4 also the parent of each commit). `fetch` (also run by
`export --fetch`) creates them without file contents (git fetch --filter=blob:none); the blobs that are read are
fetched on demand. B4 reads the file before the commit (the parent), B5 and B6 read it at the pinned commit.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

VERSION = "1"

# pair -> (selection folder, repository id, standard id of the pack, benchmark, language, task)
PAIRS = {
    "godot-b4": ("out_b4", "godot", "godot", "B4", "cpp", "rename"),
    "dotnet-b5": ("out_b5", "dotnet-runtime", "dotnet-runtime", "B5", "csharp", "rename"),
    "mozilla-b5": ("out_b5", "firefox", "mozilla", "B5", "cpp", "rename"),
    "django-b5": ("out_b5", "django", "django", "B5", "python", "rename"),
    "odoo-b5": ("out_b5", "odoo", "odoo", "B5", "python", "rename"),
    "godot-b6": ("out_b6", "godot", "godot", "B6", "cpp", "rewrite"),
    "mozilla-b6": ("out_b6", "firefox", "mozilla", "B6", "cpp", "rewrite"),
    "odoo-b6": ("out_b6", "odoo", "odoo", "B6", "python", "rewrite"),
    "django-b6": ("out_b6", "django", "django", "B6", "python", "rewrite"),
}


class ExportError(Exception):
    pass


def read_selection(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def pins_of(path):
    with open(path, encoding="utf-8") as fh:
        return {r["id"]: r for r in json.load(fh)["repos"]}


def git(clone, *args, check=True):
    p = subprocess.run(["git", "-C", clone] + list(args), capture_output=True)
    if check and p.returncode != 0:
        raise ExportError("git %s failed in %s: %s" % (" ".join(args[:3]), clone, p.stderr.decode("utf-8", "replace")[:300]))
    return p


def commits_needed(rows, pair, pinned):
    """The commits a pair reads: the parent of each commit for B4, the pinned commit otherwise."""
    if PAIRS[pair][3] == "B4":
        return sorted({r["parent"] for r in rows})
    return [pinned]


def fetch_repo(clone, url, shas):
    if not os.path.isdir(os.path.join(clone, ".git")):
        os.makedirs(clone, exist_ok=True)
        git(clone, "init", "-q")
        git(clone, "remote", "add", "origin", url)
    for sha in shas:
        if git(clone, "cat-file", "-e", sha + "^{commit}", check=False).returncode == 0:
            continue
        git(clone, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", sha)


def read_blob(clone, rev, path):
    p = git(clone, "cat-file", "blob", "%s:%s" % (rev, path), check=False)
    if p.returncode != 0:
        raise ExportError("cannot read %s at %s in %s: %s" % (path, rev[:12], clone, p.stderr.decode("utf-8", "replace")[:200]))
    return p.stdout


def lines_of(blob):
    return blob.decode("utf-8", errors="replace").replace("\r\n", "\n").split("\n")


def unit_text(lines, start, end):
    return "\n".join(lines[start - 1:end]) + "\n"


def make_task(pair, row, lines, repo):
    _, _, std, bench, lang, task = PAIRS[pair]
    start, end, path = int(row["unit_index"]), int(row["end"]), row["path"]
    text = unit_text(lines, start, end)
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if sha != row["unit_sha256"]:
        raise ExportError("%s %s:%d-%d: the text of the unit does not match unit_sha256 (%s vs %s)"
                          % (pair, path, start, end, sha[:12], row["unit_sha256"][:12]))
    tid = "%s-%s-%s" % (pair, sha[:10], hashlib.sha256(("%s:%d" % (path, start)).encode("utf-8")).hexdigest()[:6])
    rec = {"task_id": tid, "pair": pair, "benchmark": bench, "standard_id": std, "language": lang, "task": task,
           "split": row["side"], "rank": int(row["rank"]), "stratum": row["stratum"], "path": path,
           "file": "%s:%s" % (repo, path), "unit_start": start, "unit_end": end, "unit_lines": end - start + 1,
           "unit_kind": row.get("unit_kind", ""), "unit_sha256": sha, "code": text}
    if task == "rename":
        line = int(row["target_line"])
        rec.update(kind=row.get("slot") or row["stratum"], name=row["target_name"], label=row.get("label", ""))
    else:
        line = int(row["hit_line"])
        rec.update(rule=row["stratum"], hit_sub=row.get("hit_sub", ""), scope=row.get("scope", ""))
    if not start <= line <= end:
        raise ExportError("%s %s: the target line %d is outside the unit %d-%d" % (pair, path, line, start, end))
    rec["line"] = line - start + 1
    rec["line_text"] = lines[line - 1]
    if bench == "B4":
        rec.update(developer_name=row["developer_name"], change=row["change"], commit=row["commit"],
                   parent=row["parent"], day=row["day"], origin=row["origin"], n_renames=int(row["n_renames"]))
    return rec


def export_pair(pair, build_dir, sources, pins, out_dir):
    folder, repo, std, bench, lang, task = PAIRS[pair]
    rows = read_selection(os.path.join(build_dir, folder, pair + "_selection.tsv"))
    if not rows:
        raise ExportError("%s: the selection is empty" % pair)
    clone = os.path.join(sources, repo)
    cache, tasks = {}, []
    for row in rows:
        rev = row["parent"] if bench == "B4" else pins[repo]["pinned_commit"]
        key = (rev, row["path"])
        if key not in cache:
            cache[key] = lines_of(read_blob(clone, rev, row["path"]))
        tasks.append(make_task(pair, row, cache[key], repo))
    ids = [t["task_id"] for t in tasks]
    if len(set(ids)) != len(ids):
        raise ExportError("%s: task ids are not unique" % pair)
    tasks.sort(key=lambda t: (t["split"] != "dev", t["rank"], t["task_id"]))
    pdir = os.path.join(out_dir, pair)
    os.makedirs(pdir, exist_ok=True)
    body = "".join(json.dumps(t, ensure_ascii=False, sort_keys=True) + "\n" for t in tasks)
    with open(os.path.join(pdir, "tasks.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    counts = collections.Counter((t["split"], t["stratum"]) for t in tasks)
    manifest = {"schema": 1, "tool": "s3_export_bench", "tool_version": VERSION, "pair": pair, "benchmark": bench,
                "standard_id": std, "repository": repo, "pinned_commit": pins[repo]["pinned_commit"],
                "task_count": len(tasks), "tasks_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "selection_sha256": hashlib.sha256(open(os.path.join(build_dir, folder, pair + "_selection.tsv"), "rb").read()).hexdigest(),
                "counts": {"%s/%s" % k: v for k, v in sorted(counts.items())},
                "code_notice": "contains code of the pinned repository; local use only, not committed, not distributed"}
    with open(os.path.join(pdir, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return manifest


def do_fetch(pairs, build_dir, sources, pins):
    need = collections.defaultdict(set)
    for pair in pairs:
        folder, repo, _, bench, _, _ = PAIRS[pair]
        rows = read_selection(os.path.join(build_dir, folder, pair + "_selection.tsv"))
        need[repo].update(commits_needed(rows, pair, pins[repo]["pinned_commit"]))
    for repo, shas in sorted(need.items()):
        print("fetch %s: %d commit(s)" % (repo, len(shas)), file=sys.stderr)
        fetch_repo(os.path.join(sources, repo), pins[repo]["repo"], sorted(shas))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("export", "fetch"))
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--pins", required=True)
    ap.add_argument("--sources", required=True)
    ap.add_argument("--out-dir")
    ap.add_argument("--pairs", default="")
    ap.add_argument("--fetch", action="store_true", help="export: run the fetch step first")
    a = ap.parse_args(argv)
    pairs = [p for p in a.pairs.split(",") if p] or sorted(PAIRS)
    for p in pairs:
        if p not in PAIRS:
            ap.error("unknown pair %r (choose %s)" % (p, ", ".join(sorted(PAIRS))))
    pins = pins_of(a.pins)
    try:
        if a.cmd == "fetch" or a.fetch:
            do_fetch(pairs, a.build_dir, a.sources, pins)
        if a.cmd == "export":
            if not a.out_dir:
                ap.error("export needs --out-dir")
            for pair in pairs:
                m = export_pair(pair, a.build_dir, a.sources, pins, a.out_dir)
                print("%s: %d tasks, tasks_sha256 %s" % (pair, m["task_count"], m["tasks_sha256"][:16]))
    except ExportError as e:
        print("error: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
