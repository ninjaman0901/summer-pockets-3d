#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
root="$PWD/proof/reach";o=$(cat "$root/logs/baseline-path.txt")
mkdir -p "$o/tools/reach";cp tools/reach/photos.sh "$o/tools/reach/"
cd "$o"
mkdir -p proof/reach/logs
cp "$root/old.json" proof/reach/
bash tools/reach/photos.sh before old
cp -a proof/reach/before "$root/"
cp proof/reach/logs/before.log "$root/logs/"
