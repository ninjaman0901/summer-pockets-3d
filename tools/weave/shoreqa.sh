#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT="$PWD"/proof/weave CHECK_SHARE=${CHECK_SHARE:-188}
e=0
q(){ bash tools/hamlets/check.sh "$@" || e=$((e+1)); }
q atlas coast_atlas
q swim hillside --walk=obeach
q swimrun hillside --walk=obeach --sprint
q sand beach
q sea perimeter --harbor=northpier
q searev perimeter --harbor=northpier --reverse
exit "$e"
