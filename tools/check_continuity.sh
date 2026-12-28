#!/usr/bin/env bash
# Re-run the same actor tests, preserving the saved measurements.
set -eu
cd "$(dirname "$0")/.."
r=$(mktemp -d /tmp/Continuity-check.XXXXXXXX)
mkdir -p "$r/logs"
echo "Live results: $r/logs"
failures=0
check(){ local name=$1 test=$2 status=0; shift 2;
KATO_TRACE="$r/logs/$name.csv" nice -n 16 taskset -c 1-3 timeout 200s bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test.gd" -- "$@" > "$r/logs/$name.log" 2>&1 || status=$?; echo "$name status=$status $(tail -1 "$r/logs/$name.log")"; if test "$status" != 0; then failures=$((failures+1)); grep -E '^FAIL|ERROR|BLOCKED' "$r/logs/$name.log"|head -5; fi; };
check meadow grass_saddle --harbor=saddlewest
check meadow-fast grass_saddle --harbor=saddlewest --sprint
check anchors entry_book
check massif massif_links
check capewood cape_woods --harbor=capewood
check capesprint cape_woods --harbor=capewood --sprint
check campus campus_route --harbor=poolside
check regional site_loops
check banks natural_banks --harbor=weirwest
check forest natural_forest --harbor=railforest --sprint
check shore cape_walk
check beacon live_beacon --harbor=towerfoot
check gate terrace_walk
check drive terrace_walk --branches --sprint
check links kato_links
check stoops live_stoops
check village school_from_port
check coast perimeter --harbor=quay
check coast-back perimeter --harbor=quay --reverse
exit "$failures"

