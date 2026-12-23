"""Pre-filter commits for B4: candidate convention renames.

For each non-merge commit, compare identifiers removed and added within each
file of the diff. A candidate pair (old, new) has the same normalized stem,
the old name breaks a naming rule (heuristic version of the core) and the new
name follows it. Candidates are confirmed later with RefactoringMiner.
Usage: b4_prefilter.py REPO LANG(cpp|py) OUT.json [git-log path args...]
"""
import collections
import json
import re
import subprocess
import sys

repo, lang, out = sys.argv[1], sys.argv[2], sys.argv[3]
paths = sys.argv[4:]

TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
SNAKE = re.compile(r"^_{0,2}[a-z][a-z0-9]*(_[a-z0-9]+)*_{0,2}$")
CAMEL = re.compile(r"^_?[a-z]+[0-9]*[A-Z][A-Za-z0-9]*$")      # lowerCamel
PASCAL = re.compile(r"^_?[A-Z][a-z0-9]+([A-Z][a-z0-9]*)+$")    # PascalCase, 2+ words
CPP_KW = set("""alignas alignof and asm auto bool break case catch char class const constexpr const_cast continue
decltype default delete do double dynamic_cast else enum explicit export extern false float for friend goto if inline
int long mutable namespace new noexcept not nullptr operator or private protected public register reinterpret_cast
return short signed sizeof static static_assert static_cast struct switch template this throw true try typedef typeid
typename union unsigned using virtual void volatile while override final""".split())


def norm(s):
    s = re.sub(r"^(p_|r_|s_|t_|m_|a(?=[A-Z])|m(?=[A-Z])|s(?=[A-Z])|k(?=[A-Z])|g(?=[A-Z]))", "", s.lstrip("_"))
    return s.replace("_", "").lower()


def classify(old, new):
    """Return the kind of fix, or None."""
    if old == new or norm(old) != norm(new) or len(norm(old)) < 3:
        return None
    if lang in ("cpp", "mozcpp", "cs") and (old in CPP_KW or new in CPP_KW):
        return None
    # casing: camel -> snake (functions, variables, members in both standards)
    if CAMEL.match(old) and SNAKE.match(new):
        return "camel_to_snake"
    if lang == "py" and PASCAL.match(old) and SNAKE.match(new):
        return "pascal_to_snake"
    if lang == "py" and SNAKE.match(old) and "_" in old.strip("_") and PASCAL.match(new):
        return "snake_to_pascal"   # class names
    if lang == "cpp":
        # Godot parameter prefix added: x -> p_x / r_x
        if re.match(r"^[pr]_", new) and not re.match(r"^[pr]_", old) and SNAKE.match(old) and new[2:] == old:
            return "param_prefix_added"
        if re.match(r"^p_", old) and re.match(r"^r_", new) and old[2:] == new[2:]:
            return "p_to_r_prefix"
    if lang == "cs":
        if re.match(r"^(_|s_|t_)[a-z]", new) and not re.match(r"^(_|s_|t_)", old) and CAMEL.match(old) or (re.match(r"^(_|s_|t_)", new) and new.lstrip("_").split("_", 1)[-1] == old.lstrip("_") and new != old):
            return "field_prefix"
        if (CAMEL.match(old) or re.match(r"^[a-z]+$", old)) and re.match(r"^[A-Z][A-Za-z0-9]*$", new) and new[0].lower() + new[1:] == old:
            return "camel_to_pascal"
        if re.match(r"^_?[A-Z][A-Za-z0-9]*$", old) and re.match(r"^[a-z][A-Za-z0-9]*$", new) and old.lstrip("_")[0].lower() + old.lstrip("_")[1:] == new:
            return "pascal_to_camel"
    if lang == "mozcpp":
        if re.match(r"^[amskge][A-Z]", new) and new[1:] == old[:1].upper() + old[1:] and not re.match(r"^[amskge][A-Z]", old):
            return "moz_prefix_added"
        if re.match(r"^[amskge][A-Z]", old) and re.match(r"^[amskge][A-Z]", new) and old[0] != new[0] and old[1:] == new[1:]:
            return "moz_prefix_changed"
        if CAMEL.match(old) and re.match(r"^[A-Z][A-Za-z0-9]*$", new) and old[0].upper() + old[1:] == new:
            return "moz_camel_to_pascal"
    return None


cmd = ["git", "-C", repo, "log", "--no-merges", "-p", "-U0", "--no-color", "--no-renames",
       "--format=@@COMMIT %H %ad", "--date=short"]
if paths:
    cmd += ["--"] + paths
proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")

results = []
per_year = collections.Counter()
per_year_commits = collections.Counter()
kinds = collections.Counter()
commit = date = None
cur_file = None
removed = collections.defaultdict(collections.Counter)
added = collections.defaultdict(collections.Counter)
n_commits = 0


def flush():
    global removed, added
    if commit is None:
        return
    found = []
    for f in set(removed) | set(added):
        r, a = removed[f], added[f]
        only_r = {t for t in r if t not in a}
        only_a = {t for t in a if t not in r}
        if not only_r or not only_a:
            continue
        by_norm = collections.defaultdict(list)
        for t in only_a:
            by_norm[norm(t)].append(t)
        for t in only_r:
            for u in by_norm.get(norm(t), []):
                k = classify(t, u)
                if k:
                    found.append({"file": f, "old": t, "new": u, "kind": k, "removed_n": r[t], "added_n": a[u]})
    if found:
        results.append({"sha": commit, "date": date, "pairs": found})
        per_year_commits[date[:4]] += 1
        for x in found:
            per_year[date[:4]] += 1
            kinds[x["kind"]] += 1
    removed = collections.defaultdict(collections.Counter)
    added = collections.defaultdict(collections.Counter)


for line in proc.stdout:
    if line.startswith("@@COMMIT "):
        flush()
        _, commit, date = line.split()
        n_commits += 1
        cur_file = None
        continue
    if line.startswith("+++ "):
        cur_file = line[6:].strip() if line.startswith("+++ b/") else None
        continue
    if line.startswith("--- ") or line.startswith("@@") or cur_file is None:
        continue
    if line.startswith("-") or line.startswith("+"):
        body = line[1:]
        # drop line comments and strings roughly
        body = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', " ", body)
        body = re.sub(r"//.*$", " ", body) if lang in ("cpp", "mozcpp", "cs") else re.sub(r"#.*$", " ", body)
        toks = TOKEN.findall(body)
        tgt = removed if line[0] == "-" else added
        tgt[cur_file].update(toks)
flush()
proc.wait()

json.dump({"repo": repo, "commits_scanned": n_commits, "candidate_commits": len(results),
           "pairs_per_year": dict(sorted(per_year.items())),
           "commits_per_year": dict(sorted(per_year_commits.items())),
           "kinds": dict(kinds), "results": results}, open(out, "w"), indent=1)
print(repo, "scanned", n_commits, "candidate commits", len(results), "pairs", sum(kinds.values()), dict(kinds))
print(" commits/year", dict(sorted(per_year_commits.items())))
