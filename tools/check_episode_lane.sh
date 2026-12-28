#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."
unset KATO_TRACE
log=$PWD/proof/episode-lane/logs
mkdir -p "$log"
: > "$log/tests.log"
pass=0
check(){
 local name=$1 test=$2
 shift 2
 local status=0
 KATO_TRACE="$log/$name.csv" nice -n 18 taskset -c 2,3 bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test.gd" -- "$@" >"$log/$name.log" 2>&1 || status=$?
 if grep -Eq '(SCRIPT ERROR|ERROR:|^FAIL)' "$log/$name.log";then status=1;fi
 echo "$name exit=$status $(tail -1 "$log/$name.log")" | tee -a "$log/tests.log"
 if [[ $status -ne 0 ]];then pass=1;fi
}
check walk terrace_walk
check run terrace_walk --sprint
check crossing terrace_walk --branches
check crossing-fast terrace_walk --sprint --branches
check old-west terrace_walk --sprint --old-west
check kura_turn kura_turn
check kato_links kato_links
check live_stoops live_stoops
check entry_book entry_book
check site_loops site_loops
if [[ "${1:-}" == "--extended" ]];then
 check mountain_walk mountain_walk
 check natural_banks natural_banks --harbor=weirwest
 check natural_forest natural_forest --harbor=railforest --sprint
 check perimeter perimeter --harbor=quay
 check perimeter-back perimeter --harbor=quay --reverse
fi
exit $pass

