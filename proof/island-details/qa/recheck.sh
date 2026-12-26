#!/usr/bin/env bash
# Local reproduction of the 29 route and geometry cases, serial only.
# Logs are printed to the terminal; nothing in this evidence folder is changed.
set -eu
cd "$(dirname -- "$0")/../../.."
test -r project.godot
bash run-cape.sh --check
sha256sum -c --quiet proof/island-details/qa/scene3.sha256
declare -i count=0
run() {
    test_name=$1
    tag=$2
    shift 2
    count+=1
    printf '\n[%d] %s\n' "$count" "$tag"
    bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test_name.gd" -- "$@"
}

run lane_fork fork --harbor=alley
run shop_walk shop --harbor=shopwalk
run school_ascent ascent --harbor=poolside
run gate_attic attic --harbor=dormer
run seal seal --harbor=campus
run singlegrade gate --harbor=gateexit
run grade_profile profile --harbor=gateexit
run equal_stations stations --harbor=gateexit
run homes homes --harbor=pooldescent
run singlegrade schoolwalk --harbor=schoolwalk
run grade_atlas atlas --harbor=gateexit

run shore_lane seawall --harbor=quay
run hamlet_walk hamlet --harbor=quay
run lane_walk lane
run harbor_walk berth
run harbor_walk empty --vacant
run cape_walk cape
run cape_controls controls
run hill_hamlets hillside
run mountain_walk mountain
run outer_walk outer
run shore_edge south
run fishing_track fishing
run outer_shelf shelf
run naruse_court naruse
run mountain_grove grove
run mountain_landing landing
run mountain_surface surface
run round_island_walk ring
printf '\n%d official checks finished. Running additional crossing.\n' "$count"
bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "$PWD/proof/island-details/qa/verify_detail_span.gd" -- --harbor=poolside
