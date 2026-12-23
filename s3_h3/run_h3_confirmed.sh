#!/usr/bin/env bash
# Coverage map and controls of H3-S3 for the confirmed Django task lists. Safe to run again.
set -eo pipefail
P="$(cd "$(dirname "$0")/.." && pwd)"
W=$HOME/athena_s3
PIN=80c997fc23b08897d8611b5439c1877485a4676f
SEL=("$P/s3_confirmed/out_b5/django-b5_selection.tsv" "$P/s3_confirmed/out_b6/django-b6_selection.tsv")
MAP=$P/s3_covmap/confirmed
RES=$P/s3_h3/controls_confirmed
mkdir -p "$W" "$MAP" "$RES"

echo "=== 1/5 environment $(date +%T)"
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,12) else "Python 3.12 or later is needed, found " + sys.version.split()[0])'
[ -x "$W/venv_h3/bin/python" ] && "$W/venv_h3/bin/python" -m pip --version >/dev/null 2>&1 || python3 -m venv --clear "$W/venv_h3"
PY=$W/venv_h3/bin/python
"$PY" -m pip install -q asgiref==3.14.0 sqlparse==0.6.1 tblib==3.2.2

echo "=== 2/5 Django at the pin $(date +%T)"
DJ=$W/django_pin
if [ ! -d "$DJ/.git" ]; then git init -q "$DJ"; git -C "$DJ" remote add origin https://github.com/django/django.git; fi
if [ "$(git -C "$DJ" rev-parse -q --verify HEAD || true)" != "$PIN" ]; then
  git -C "$DJ" fetch -q --depth=1 origin $PIN
  git -C "$DJ" checkout -q FETCH_HEAD
fi
git -C "$DJ" rev-parse HEAD

echo "=== 3/5 coverage map $(date +%T)"
if [ ! -s "$MAP/cov_tasks.json" ]; then
  COV=$(mktemp -d "$W/covout.XXXXXX")
  "$PY" "$P/s3_covmap/s3_covmap_watch.py" "${SEL[@]}" > "$MAP/watch.json"
  echo "--- quick check of the recorder with two processes"
  SM=$(mktemp -d "$W/covsmoke.XXXXXX")
  PYTHONPATH=$DJ PYTHONDONTWRITEBYTECODE=1 COVMAP_WATCH=$MAP/watch.json COVMAP_OUT=$SM \
    "$PY" "$P/s3_covmap/s3_covmap_run.py" "$DJ" --parallel 2 -v 0 basic queries > "$MAP/smoke.log" 2>&1 || true
  N=$(cat "$SM"/covmap_*.jsonl 2>/dev/null | wc -l || true)
  echo "tests recorded: $N"
  [ "$N" -gt 0 ] || { tail -n 20 "$MAP/smoke.log"; echo "STOP: the recorder records nothing"; exit 1; }
  PYTHONPATH=$DJ PYTHONDONTWRITEBYTECODE=1 COVMAP_WATCH=$MAP/watch.json COVMAP_OUT=$COV \
    "$PY" "$P/s3_covmap/s3_covmap_run.py" "$DJ" --parallel 2 -v 1 2>&1 | tee "$MAP/suite.log" || true
  grep -E "^Ran [0-9]+ tests" "$MAP/suite.log" || { echo "STOP: the test suite did not finish"; exit 1; }
  "$PY" "$P/s3_covmap/s3_covmap_report.py" "$COV" "${SEL[@]}" --json "$MAP/cov_tasks.tmp" > "$MAP/covmap_report.md"
  grep -E "tasks with at least one covering test: [1-9]" "$MAP/covmap_report.md" || { echo "STOP: the map is empty"; exit 1; }
  mv "$MAP/cov_tasks.tmp" "$MAP/cov_tasks.json"
fi
sed -n 1,30p "$MAP/covmap_report.md"

echo "=== 4/5 controls $(date +%T)"
WORK=$(mktemp -d "$W/h3work.XXXXXX")
for c in identity break_body rename_suffix def_only; do
  echo "--- $c $(date +%T)"
  "$PY" "$P/s3_h3/s3_h3_run.py" --repo "$DJ" --work "$WORK" --out "$RES" --selection "${SEL[@]}" \
    --map "$MAP/cov_tasks.json" --control "$c" 2>&1 | tee -a "$RES/controls.log"
done
rm -rf "$WORK"

echo "=== 5/5 summary $(date +%T)"
"$PY" - "$RES" <<'SUM'
import collections, json, sys
d = sys.argv[1]
t = json.load(open(d + "/h3_tasks.json"))
print("eligible", t["eligible"], "left out", dict(collections.Counter(t["left_out"].values())))
c = collections.defaultdict(collections.Counter)
for line in open(d + "/h3_results.jsonl", encoding="utf-8"):
    r = json.loads(line)
    c[r["key"]][r["result"]] += 1
for k in sorted(c):
    print(k, sum(c[k].values()), dict(c[k]))
SUM
