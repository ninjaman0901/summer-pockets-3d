#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export K_VISIT="$PWD/proof/hamlets/live"
mkdir -p "$K_VISIT"
g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
p=proof/hamlets/logs
export KATO_TRACE=$PWD/$p/from-gate.csv
bash tools/hamlets/low-load.sh nice -n 15 taskset -c 1-3 timeout 360s "$g" --path "$PWD" --display-driver x11 --position 4020,3000 --windowed --resolution 1440x810 --rendering-method gl_compatibility --audio-driver Dummy --fixed-fps 60 --script res://tests/verify_hamlet_survey.gd -- --harbor=gateexit --walk=kvisit >"$p/from-gate.log" 2>&1 || { grep -E 'ERROR|FAIL|CONTACT' "$p/from-gate.log"|head -8; tail -5 "$p/from-gate.log"; exit 2; }
tail -1 "$p/from-gate.log"
