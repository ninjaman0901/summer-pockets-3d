#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
e=0
check(){ bash tools/hamlets/check.sh "$@" || e=1; }
if [[ "${1:-main}" = main ]]; then
 bash tools/hamlets/visit.sh || e=1
 check front-run hamlet_gate --harbor=gateexit --walk=kyards
 check sprints hamlet_gate --harbor=gateexit --walk=kround --sprint --reverse
 check walk hamlet_gate --harbor=gateexit --walk=kround
else
 check gate-old singlegrade --harbor=schoolwalk
 check gate-up singlegrade --harbor=gateexit
 check pool campus_route --harbor=poolside
 check seafront seahouse_doors --harbor=pooldescent
 check coast perimeter --harbor=quay
 check coast-back perimeter --harbor=quay --reverse
fi
exit $e
