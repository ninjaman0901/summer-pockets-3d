#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
p=$PWD/proof/torii
stage=${1:?before or after}
g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
export SHOT="$p/$stage"
mkdir -p "$SHOT"
CHECK_SHARE=${CHECK_SHARE:-108} bash tools/hamlets/low-load.sh nice -n 15 taskset -c 1-4 timeout 360s "$g" --path "$PWD" --display-driver x11 --windowed --position 4020,3000 --resolution "${RES:-1440x810}" --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60 --script "res://tests/capture_hamlets.gd" -- --poses="res://proof/torii/${2:-poses}.json" >"$p/logs/$stage.log" 2>&1 || { tail -20 "$p/logs/$stage.log";exit 2; }
grep -c '^VIEW ' "$p/logs/$stage.log"
