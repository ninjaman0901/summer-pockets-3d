#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
r="${J_ROOT:-$PWD/proof/hamlets}"
mkdir -p "$r/logs"
export PLOT_STARTS="$r/optional-starts.json"
check(){ local name=$1 test=$2 status=0; shift 2;
KATO_TRACE="$r/logs/$name.csv" bash tools/hamlets/low-load.sh nice -n 16 taskset -c 1-2 timeout 350s bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$test.gd" -- "$@" > "$r/logs/$name.log" 2>&1 || status=$?; echo "$name status=$status $(tail -1 "$r/logs/$name.log")"; if test "$status" != 0; then failures=$((failures+1)); grep -E '^FAIL|ERROR|BLOCKED' "$r/logs/$name.log"|head -5; fi; };
failures=0
case "${1:-}" in
  "") ;;
  *) check "$@"; exit "$failures";;
esac
