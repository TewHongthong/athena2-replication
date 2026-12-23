#!/usr/bin/env bash
# H3-S3 on the test round: applies the Django outputs of none and graph to Django at the pin and runs the covering tests.
# May be started while the test round is still running: it waits until the Django runs of all five models are complete.
# Reads the trials only; calls no model and needs no key. Running it again resumes.
#   RUNS=<folder of the s3test_* run folders> bash run_h3_test.sh          wait, then run
#   RUNS=<folder of the s3test_* run folders> bash run_h3_test.sh status   counts only
set -eo pipefail
P="$(cd "$(dirname "$0")/.." && pwd)"
W="$HOME/athena_s3"; DJ="$W/django_pin"; PY="$W/venv_h3/bin/python"
PIN=80c997fc23b08897d8611b5439c1877485a4676f
T="${RUNS:-$P/athena-sim/runs}"; RES="$P/s3_h3/test_confirmed"; MAP="$P/s3_covmap/confirmed/cov_tasks.json"
SEL=("$P/s3_confirmed/out_b5/django-b5_selection.tsv" "$P/s3_confirmed/out_b6/django-b6_selection.tsv")
TRIALS=()
for m in luna gemini31fl qwen35_9b_or_s2 gemma4_s3 deepseek41f_s3; do for p in django-b5 django-b6; do
  TRIALS+=("$T/s3test_${m}_${p}_meta/trials.jsonl"); done; done

left() {   # trials still missing in the ten runs (51 x 21 for b5, 64 x 21 for b6)
  python3 -I - "${TRIALS[@]}" <<'PY'
import json, os, sys
miss = 0
for p in sys.argv[1:]:
    want = (51 if "django-b5" in p else 64) * 21
    ok = set()
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            try: t = json.loads(line)
            except ValueError: continue
            if t.get("key") and not t.get("error"): ok.add(t["key"])
    miss += max(0, want - len(ok))
print(miss)
PY
}
echo "Django trials still missing: $(left)"
[ "${1:-}" = status ] && exit 0
"$PY" -c 'import sys, asgiref, sqlparse, tblib; assert sys.version_info >= (3, 12)' || { echo "STOP: $PY is not ready; run s3_h3/run_h3_confirmed.sh first"; exit 1; }
[ "$(git -C "$DJ" rev-parse HEAD)" = "$PIN" ] || { echo "STOP: $DJ is not at the pin"; exit 1; }
[ -z "$(git -C "$DJ" status --porcelain --untracked-files=no)" ] || { echo "STOP: $DJ has changed files"; exit 1; }
[ -s "$MAP" ] || { echo "STOP: no coverage map"; exit 1; }
while n=$(left); [ "$n" != 0 ]; do echo "$(date '+%F %T') waiting for the test round: $n Django trials missing"; sleep 120; done
mkdir -p "$RES"
WORK=$(mktemp -d "$W/h3work.XXXXXX"); trap 'rm -rf "$WORK"' EXIT
"$PY" "$P/s3_h3/s3_h3_run.py" --repo "$DJ" --work "$WORK" --out "$RES" --selection "${SEL[@]}" --map "$MAP" \
  --trials "${TRIALS[@]}" --conditions none,graph --split test --workers "${WORKERS:-2}" 2>&1 | tee -a "$RES/run.log"
python3 -I - "$RES" <<'PY'
import json, sys
j = {(x["task"], x["key"]) for x in map(json.loads, open(sys.argv[1] + "/h3_jobs.trials.jsonl", encoding="utf-8"))}
r = [json.loads(x) for x in open(sys.argv[1] + "/h3_results.jsonl", encoding="utf-8")]
d = {(x["task"], x["key"]) for x in r}
bad = sum(x["result"] == "tool_error" for x in r)
print("outputs %d, with a result %d, tool errors %d" % (len(j), len(j & d), bad))
print("---- H3 DONE ----" if j <= d and not bad else "not complete; run the script again")
PY
