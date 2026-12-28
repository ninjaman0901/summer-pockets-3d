#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
failures=0
check(){ bash tools/hillside/check.sh "$@" || failures=$((failures+1)); }
if [[ "${1:-}" == long ]];then
 check run-poollink hillside --harbor=pooldescent --walk=poollink --sprint
 check run-piercove hillside --walk=piercove --sprint
 check run-pierschool hillside --walk=pierschool --sprint
 check run-ringcove hillside --walk=ringcove --sprint
elif [[ "${1:-}" == gate ]];then
 for flag in "" --branches --sprint;do check completeGate$flag terrace_walk $flag; done
else
for pair in "${@:-link:midfork}"; do
 job=${pair%:*};loc=${pair#*:}
 for flag in "" --sprint; do check new-$job$flag hillside --walk=$job --harbor=$loc $flag; done
done
fi
exit "$failures"
