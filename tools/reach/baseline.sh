#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export M="${M:-$PWD/../Summer-Pockets-3D-P1-AoUpland-Preview}" J_ROOT="$PWD/proof/reach" CHECK_SHARE=168
export OLD="${OLD:-$(mktemp -d "$HOME/.cache/cape-mwalk.XXXXXXXX")}"
echo "$OLD" >"$J_ROOT/logs/baseline-path.txt"
printf 'Scratch QA: %s\n' "$OLD"
cp -a --reflink=auto "$M"/{.godot,assets,lighting,project.godot,scenes,scripts,tests,tools,run-summer-pockets.sh} "$OLD/"
python -B tools/reach/baseline.py
cd "$OLD"
bash tools/hamlets/check.sh baseline hillside --harbor=lasthouse --walk=oldvisit --sprint
