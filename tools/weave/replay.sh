#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT="$PWD"/proof/weave CHECK_SHARE=${CHECK_SHARE:-192}
e=0
q(){ local n="$1";shift; bash tools/hamlets/check.sh "$n" hillside "$@" || e=$((e+1)); }
for k in "$@";do
case "$k" in
w) q shopwalk --harbor=oshop --walk=oweave;;
r) q shoprun --harbor=oshop --walk=oweave --sprint;;
v) q allstoops --harbor=oshop --walk=ovisits;;
x) q allruns --harbor=oshop --walk=ovisits --sprint;;
a) q hillonly --harbor=ohigh --walk=ohill --sprint;;
esac
done
exit "$e"
