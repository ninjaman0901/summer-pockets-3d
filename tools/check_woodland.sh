#!/usr/bin/env bash
# Re-run the same actor tests, preserving the saved measurements.
set -eu
cd "$(dirname "$0")/.."
r=$(mktemp -d /tmp/Woodland-check.XXXXXXXX)
mkdir -p "$r/logs"
echo "Live results: $r/logs"
failures=0
check(){ local name=$1 test=$2 status=0; shift 2;
KATO_TRACE="$r/logs/$name.csv" nice -n 16 taskset -c 1-3 timeout 200s bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test.gd" -- "$@" > "$r/logs/$name.log" 2>&1 || status=$?; echo "$name status=$status $(tail -1 "$r/logs/$name.log")"; if test "$status" != 0; then failures=$((failures+1)); grep -E '^FAIL|ERROR|BLOCKED' "$r/logs/$name.log"|head -5; fi; };
check fork rail_fork --harbor=railentry
check naruse naruse_court
check fork-fast rail_fork --harbor=railentry --sprint
check anchors entry_book
check forest natural_forest --harbor=railforest
check forest-fast natural_forest --harbor=railforest --sprint
check regional site_loops
check outer outer_walk
check shore cape_walk
check beacon live_beacon --harbor=towerfoot
check meadow grass_saddle --harbor=saddlewest --sprint
check fields cape_woods --harbor=capewood --sprint
check main terrace_walk
check west terrace_walk --branches --sprint
check school campus_route --harbor=poolside
check banks natural_banks --harbor=weirwest
check coast perimeter --harbor=quay
check coast-back perimeter --harbor=quay --reverse
check approach naruse_steps --harbor=narusewest
check approach-fast naruse_steps --harbor=narusewest --sprint
check doorstreet home_row --harbor=foresthomes
check doorstreet-fast home_row --harbor=foresthomes --sprint
exit "$failures"

