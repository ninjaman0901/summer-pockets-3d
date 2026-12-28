#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT=$PWD/proof/ao CHECK_SHARE=165
nfail=0
run(){ bash tools/hamlets/check.sh "$@" || nfail=$((nfail+1));}
if [[ "${1:-}" == "core" ]];then
 run tree_tests mountain_grove
 run first_walk mountain_walk
 run normal hillside --harbor=ao --walk=ao
 run backward hillside --harbor=ao --walk=ao --sprint --reverse
 run hillside_explore hillside --harbor=aotrail --walk=aofull
 run hillside_sprint hillside --harbor=aotrail --walk=aofull --sprint --reverse
elif [[ "${1:-}" == "outer" ]];then
 run arrivals mountain_landing
 run map coast_atlas
 run school hamlet_gate --harbor=gateexit --walk=kvisit
 run kamome hillside --harbor=midfork --walk=link --sprint
 run luggage torii_lane --harbor=bayfork --sprint
 run clubhouse hideout_bank
 run shore hillside --walk=kpier --sprint
else
 for key in ao aotrail aoroot aofield aocrown; do
  bash tools/hamlets/low-load.sh nice -n 14 taskset -c 1-3 timeout 120s bash visit-ao.sh "$key" --check-start > "$J_ROOT/logs/start-$key.log" 2>&1 || { tail -8 "$J_ROOT/logs/start-$key.log";exit 1; }
  tail -1 "$J_ROOT/logs/start-$key.log"
 done
 bash run-summer-pockets.sh --check
fi
exit "$nfail"
