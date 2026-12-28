#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
for key in lane alley lanerear slope uphill eastbank westbank mirror bend quay bayfork junction; do
 CHECK_SHARE=${CHECK_SHARE:-164} bash tools/hamlets/low-load.sh nice -n 16 taskset -c 1-3 timeout 120s bash visit-lane.sh "$key" --check-start > "proof/torii/logs/start-$key.log" 2>&1 || { tail -8 "proof/torii/logs/start-$key.log";exit 1; }
 tail -1 "proof/torii/logs/start-$key.log"
done
bash run-summer-pockets.sh --check
