#!/usr/bin/env python3
"""Trial records of Study 3 without the code of the pinned repositories.

  python3 strip_trials_s3.py --out ../runs RUN_FOLDER [...]
  python3 strip_trials_s3.py --index ../../athena-corpus/pins/study3_tasks.tsv --bench <folder with one folder per pair>

study3_pins.json allows the commit hashes, paths and scripts to be distributed, and no code. The run folders of Study 3
hold code in the prompts and in the answers. This tool copies trials.jsonl, config.json and summary.md of each run folder
and replaces every text that can hold code by its SHA-256 (field <name>_sha256): the prompt, the raw answer, the reasoning
text of the answer and the messages of the checkers; for a rewrite task also the named line of the unit. The rewritten unit
(parsed.code) is replaced by "sha256:<digest>", so that equal outputs stay equal. The message of a failed request is cut to
its kind. Everything else is unchanged: keys, task, condition, proposed name, metrics, tokens, cost, provider, response
identifier. Local folders in config.json are cut to the part inside the repository. The tool stops when a text of more than
200 characters or with a line break is left.

--index writes the list of the confirmed tasks (identifier, pair, place, SHA-256 of the unit) without code."""
import argparse, hashlib, json, os, re, shutil, sys

LIMIT = 200
FIELDS = ["pair", "split", "rank", "stratum", "task_id", "path", "unit_start", "unit_end", "line", "unit_sha256"]


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def cut(d, k):
    if isinstance(d, dict) and d.get(k) is not None:
        v = d.pop(k)
        d[k + "_sha256"] = sha(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, sort_keys=True))


def strip(r):
    cut(r, "prompt"); cut(r, "raw_response")
    if r.get("task") == "rewrite":
        cut(r, "name")
    p = r.get("parsed")
    if isinstance(p, dict):
        cut(p, "reasoning")
        if p.get("code") is not None:
            p["code"] = "sha256:" + sha(str(p["code"]))
    detail = (r.get("metrics") or {}).get("detail")
    cut(detail, "messages"); cut(detail, "parse")
    if r.get("error"):
        m = re.search(r"HTTP \d+|unexpected response shape", str(r["error"]))
        r["error"] = str(r["error"]).split(":")[0] + (": " + m.group(0) if m else "")
    return r


def check(v, where):
    if isinstance(v, dict):
        for k, x in v.items():
            check(x, where + "." + k)
    elif isinstance(v, list):
        for x in v:
            check(x, where + "[]")
    elif isinstance(v, str) and (len(v) > LIMIT or "\n" in v):
        sys.exit("STOP: %s still holds a long text: %r" % (where, v[:80]))


def local(v):
    if isinstance(v, dict):
        return {k: local(x) for k, x in v.items()}
    if isinstance(v, list):
        return [local(x) for x in v]
    if isinstance(v, str) and re.match(r"(/|[A-Za-z]:\\)", v):
        i = v.find("athena-sim/")
        return v[i:] if i >= 0 else os.path.basename(v.rstrip("/"))
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out"); ap.add_argument("--index"); ap.add_argument("--bench"); ap.add_argument("runs", nargs="*")
    a = ap.parse_args()
    if a.index:
        rows = []
        for pair in sorted(x for x in os.listdir(a.bench) if os.path.isdir(os.path.join(a.bench, x))):
            with open(os.path.join(a.bench, pair, "tasks.jsonl"), encoding="utf-8") as f:
                rows += [json.loads(x) for x in f if x.strip()]
        rows.sort(key=lambda t: (t["pair"], t["split"], int(t["rank"])))
        with open(a.index, "w", encoding="utf-8", newline="\n") as f:
            f.write("\t".join(FIELDS) + "\n")
            f.writelines("\t".join(str(t[k]) for k in FIELDS) + "\n" for t in rows)
        print("tasks", len(rows))
    n = 0
    for d in a.runs:
        run = os.path.basename(os.path.normpath(d)); out = os.path.join(a.out, run)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(d, "trials.jsonl"), encoding="utf-8") as f, \
             open(os.path.join(out, "trials.jsonl"), "w", encoding="utf-8", newline="\n") as g:
            for line in f:
                if line.strip():
                    r = strip(json.loads(line)); check(r, run)
                    g.write(json.dumps(r, ensure_ascii=False) + "\n"); n += 1
        with open(os.path.join(d, "config.json"), encoding="utf-8") as f, \
             open(os.path.join(out, "config.json"), "w", encoding="utf-8", newline="\n") as g:
            json.dump(local(json.load(f)), g, ensure_ascii=False, indent=2); g.write("\n")
        shutil.copyfile(os.path.join(d, "summary.md"), os.path.join(out, "summary.md"))
    if a.runs:
        print("run folders %d, records %d" % (len(a.runs), n))


if __name__ == "__main__":
    main()
