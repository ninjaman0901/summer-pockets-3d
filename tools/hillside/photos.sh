#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
p=$PWD/proof/hillside
j="${1:-after}"
mkdir -p "$p/$j" "$p/attic-$j"
g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
for name in continuity home_window; do
  poses=views; where="$p/$j"
  if [ "$name" = home_window ];then poses=window; where="$p/attic-$j";fi
  if [ -n "${2:-}" ];then if [ "$name" = continuity ];then poses="$2";elif [ "$2" != final_views ];then break;fi;fi
  if ! test -s "$p/$poses.json"; then printf "No such camera list: %s\n" "$poses" >&2;exit 1; fi
  SHOT="$where" nice -n 14 taskset -c 1-4 timeout 320s "$g" --path "$PWD" --display-driver x11 --windowed --position 4020,3000 --resolution 1280x720 --audio-driver Dummy --rendering-method gl_compatibility --fixed-fps 60 --script "res://tests/capture_$name.gd" -- --poses="res://proof/hillside/$poses.json" >"$p/logs/$j-$name.log" 2>&1 || { tail "$p/logs/$j-$name.log";exit 2; }
  grep -c '^VIEW ' "$p/logs/$j-$name.log"
done
