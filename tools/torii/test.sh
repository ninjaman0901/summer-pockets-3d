#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT="$PWD/proof/torii" CHECK_SHARE=${CHECK_SHARE:-128}
run(){ local n=$1;shift; bash tools/hamlets/check.sh "$n" "$@" --trace="$J_ROOT/logs/$n.csv"; }
case "${1:-all}" in
court)run pocket torii_lane --harbor=lane --court --sprint;;
walk)run full_walk torii_lane --harbor=bayfork;;
jog)run full_sprint torii_lane --harbor=bayfork --sprint;;
original)run old_fork lane_fork --harbor=alley;run split bay_split --harbor=bayfork;;
*)run full_sprint torii_lane --harbor=bayfork --sprint;run full_walk torii_lane --harbor=bayfork;run old_fork lane_fork --harbor=alley;run split bay_split --harbor=bayfork;;
esac
