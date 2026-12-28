#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
g="$(ls ~/.local/opt/*/Godot_v4.4.1*linux*|head -1)"
log="$PWD/proof/reach/logs/import.log"
CHECK_SHARE=140 bash tools/hamlets/low-load.sh nice -n 15 taskset -c 1-4 timeout 280s "$g" --path "$PWD" --display-driver x11 --position 4020,3000 --audio-driver Dummy --import --rendering-method gl_compatibility >"$log" 2>&1 || { tail -20 "$log"; exit 1; }
grep -E 'ERROR|SCRIPT|WARN' "$log"|head || :
