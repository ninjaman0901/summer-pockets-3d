#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
p=$PWD/proof/hamlets
j="${1:-after}"
mkdir -p "$p/$j" "$p/attic-$j"
g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
for name in hamlets home_window; do
  poses=${2:-views}; where="$p/$j"
  if [ "$name" = home_window ];then test -z "${2:-}" || break; poses=window; where="$p/attic-$j";fi
  SHOT="$where" bash tools/hamlets/low-load.sh nice -n 14 taskset -c 1-4 timeout 320s "$g" --path "$PWD" --display-driver x11 --windowed --position 4020,3000 --resolution 1440x810 --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60 --script "res://tests/capture_$name.gd" -- --poses="res://proof/hamlets/$poses.json" >"$p/logs/$j-$name.log" 2>&1 || { tail "$p/logs/$j-$name.log";exit 2; }
  grep -c '^VIEW ' "$p/logs/$j-$name.log"
done
