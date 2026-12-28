#!/usr/bin/env bash
# Capture the actual desktop build; don't rely on camera folders alone for movement.
set -euo pipefail
cd "$(dirname "$0")/../.."
p="$PWD/proof/hillside"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash visit-hillside.sh --check | tee "$p/logs/check-run.log"
bash tools/hillside/longwalk.sh reveal:capewood
for loc in middlelane midfork capewood eastrow twolots gateinside; do
 bash tools/hillside/check.sh "start-$loc" harbor_start "--harbor=$loc"
done
nice -n 14 taskset -c 1-4 timeout 90s bash run-summer-pockets.sh --engine-args --display-driver x11 --position 4020,3000 --audio-driver Dummy --windowed --resolution 1280x720 --rendering-method gl_compatibility --quit-after 90 -- --harbor=middlelane >"$p/logs/full-launch.log" 2>&1
if grep -nE '^(ERROR|SCRIPT ERROR|FAIL|WARNING)' "$p/logs/full-launch.log";then exit 3;fi
bash tools/hillside/photos.sh after final_views
bash tools/hillside/check.sh regional site_loops
bash tools/hillside/check.sh head-atlas coast_atlas
bash tools/hillside/check.sh forest cape_woods --harbor=capewood
bash tools/hillside/check.sh forest-rush cape_woods --harbor=capewood --sprint
python -B tools/hillside/inspect_j.py --more run-poollink run-piercove run-pierschool run-ringcove new-reveal new-reveal--sprint --output "$p/measure/routes.json" >"$p/logs/routes.log"
grep -E '^FAIL|^totals|^startup|^legacy' "$p/logs/routes.log"
