#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT=$PWD/proof/reach CHECK_SHARE=168
fail=0
check(){ bash tools/hamlets/check.sh "$@" || fail=$((fail+1)); }
bash tools/hamlets/low-load.sh nice -n14 taskset -c 1-3 timeout 110 bash visit-reach.sh kamometrail --check-start >"$J_ROOT/logs/entry-kamometrail.log" 2>&1 || fail=$((fail+1))
bash tools/hamlets/low-load.sh nice -n14 taskset -c 1-3 timeout 110 bash visit-reach.sh piratecove --check-start >"$J_ROOT/logs/entry-piratecove.log" 2>&1 || fail=$((fail+1))
check ready reach_nodes
check forks rail_fork --harbor=railentry --sprint
check brush natural_forest --harbor=railforest --sprint
check oldrill rill_bank --harbor=railrest
check realshop shop_fork --harbor=shopdoor --sprint
check shoreline perimeter --harbor=quay 
check shorelineback perimeter --harbor=quay --reverse
exit "$fail"
