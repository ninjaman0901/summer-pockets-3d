#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
p="$PWD/proof/hillside"; g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
FOREST_SCAN="$1" nice -n 14 taskset -c 1-4 timeout 150s "$g" --path "$PWD" --display-driver x11 --windowed --position 4020,3000 --resolution 640x360 --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60 --script res://tests/verify_forest_fit.gd >"$p/logs/$2-tree.log" 2>&1; r=$?
tail -5 "$p/logs/$2-tree.log"; ls -lh "$1".mesh; exit $r
