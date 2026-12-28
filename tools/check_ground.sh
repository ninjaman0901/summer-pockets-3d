#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
B="$PWD/proof/natural-walk"
name="$1"; shift; check="$1"; shift
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ $check == capture ]]; then
  SHOT="$B/$name" nice -n 10 bash run-summer-pockets.sh --engine-args --audio-driver Dummy --rendering-method gl_compatibility --position 40,40 --resolution 1280x720 --fixed-fps 60 --script res://tests/capture_harbor_massif.gd -- --poses=res://proof/natural-walk/poses.json --harbor=ridgeview "$@" > "$B/checks/$name.log" 2>&1
elif [[ $check == verify_forest_fit ]]; then
  nice -n 10 bash run-summer-pockets.sh --engine-args --audio-driver Dummy --rendering-method gl_compatibility --position 40,40 --resolution 1280x720 --fixed-fps 60 --script res://tests/verify_forest_fit.gd -- "$@" > "$B/checks/$name.log" 2>&1
else
  nice -n 10 bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/$check.gd" -- "$@" > "$B/checks/$name.log" 2>&1
fi
tail -3 "$B/checks/$name.log"
