#!/usr/bin/env bash
# Finished matched frames and full-world regressions. Only one process at a time.
set -eu
cd "$(dirname "$0")/../.."
bad=0
testit(){ bash tools/hamlets/check.sh "$@" || bad=1; }
bash visit-hamlets.sh --check | tee proof/hamlets/logs/preflight.log
bash tools/hamlets/photos.sh after || bad=1
bash tools/hamlets/low-load.sh nice -n 15 taskset -c 1-4 timeout 180s bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --quit-after 100 >proof/hamlets/logs/default-launch.log 2>&1 || bad=1
grep -E 'ERROR|FAIL|WARNING' proof/hamlets/logs/default-launch.log && bad=1 || :
testit atlas coast_atlas
testit pier-turn hillside --walk=kpier --sprint
testit original-woods hillside --harbor=midfork --walk=link --sprint
exit "$bad"
