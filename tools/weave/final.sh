#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT="$PWD"/proof/weave CHECK_SHARE=${CHECK_SHARE:-195}
e=0
q(){ bash tools/hamlets/check.sh "$@" || e=$((e+1)); }
for k in "$@";do
case "$k" in
f) q ferrywalk hillside --walk=oferry ;;
r) q ferryrun hillside --walk=oferry --sprint ;;
n) q oreach hillside --harbor=oshop --walk=oreach --sprint ;;
c) q piercove hillside --walk=piercove --sprint ;;
a) q aofull hillside --harbor=aotrail --walk=aofull --sprint ;;
s) q launch cape_start --harbor=oshop ;;
t) bash tools/weave/replay.sh w r v x || e=$((e+1));;
p) bash tools/weave/check.sh approaches || e=$((e+1));;
b) bash tools/weave/shoreqa.sh || e=$((e+1));;
esac
done
echo "failed groups $e"
exit "$e"
