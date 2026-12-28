#!/usr/bin/env bash
# Re-run the same actor tests, preserving the saved measurements.
set -eu
cd "$(dirname "$0")/.."
r=$(mktemp -d /tmp/BreathingIsland-check.XXXXXXXX)
mkdir -p "$r/logs"
echo "Live results: $r/logs"
export PLOT_STARTS="$r/optional-starts.json"
failures=0
check(){ local name=$1 test=$2 status=0; shift 2;
KATO_TRACE="$r/logs/$name.csv" nice -n 16 taskset -c 1-3 timeout 350s bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test.gd" -- "$@" > "$r/logs/$name.log" 2>&1 || status=$?; echo "$name status=$status $(tail -1 "$r/logs/$name.log")"; if test "$status" != 0; then failures=$((failures+1)); grep -E '^FAIL|ERROR|BLOCKED' "$r/logs/$name.log"|head -5; fi; };
check doors-land-fast breathing --harbor=foresthomes --sprint
check tour home_wear --harbor=pooldescent --tour
check doorstreet-fast home_row --harbor=foresthomes --sprint
check anchors entry_book
check doors-land breathing --harbor=foresthomes
check back-land breathing --harbor=orchard --coast-only --reverse
check back-land-fast breathing --harbor=orchard --coast-only --reverse --sprint
check doorstreet home_row --harbor=foresthomes
check school campus_route --harbor=poolside
check doors home_wear --harbor=pooldescent
check banks natural_banks --harbor=weirwest
check opposite seahouse_doors --harbor=pooldescent
check longshop shop_fork --harbor=shopdoor --west-first
check ship-walk natural_forest --harbor=railforest
check beacon live_beacon --harbor=towerfoot
check regional site_loops
check seashore shore_edge
check seafoyer beach
check oldspan coast_links
check south-steps cape_walk
check coast perimeter --harbor=quay
check coast-back perimeter --harbor=quay --reverse
check head-atlas coast_atlas
check shop-east shop_fork --harbor=shopdoor --sprint
check oldship natural_forest --harbor=railforest --sprint
exit "$failures"
