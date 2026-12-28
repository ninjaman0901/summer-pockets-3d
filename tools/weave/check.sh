#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT="$PWD"/proof/weave CHECK_SHARE=${CHECK_SHARE:-192}
e=0
q(){ bash tools/hamlets/check.sh "$@" || e=$((e+1)); }
case ${1-approaches} in
 approaches)
  q oshort hillside --walk=oshort --sprint
  q owest o_walk --harbor=shopdoor --sprint --out-and-back
  q oeast o_walk --harbor=shopdoor --sprint --out-and-back --east-first
  q onorth o_walk --harbor=schoolwalk --sprint
  q oaprons hillside --walk=oaprons --sprint
  q okmiddle hillside --walk=okmiddle
  q atlas coast_atlas
  ;;
esac
exit "$e"
