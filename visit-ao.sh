#!/usr/bin/env bash
# M: approach the root bend on foot.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
key=${1:-ao}
if (($#));then shift;fi
case "$key" in
 ao|aotrail|aoroot|aofield|aocrown) ;;
 *) echo 'bash visit-ao.sh [ao|aotrail|aoroot|aofield|aocrown]';exit 2;;
esac
if [[ ${1-} == --check-start ]];then
 exec bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --audio-driver Dummy --script res://tests/verify_cape_start.gd -- "--harbor=$key"
fi
exec bash run-summer-pockets.sh -- "--harbor=$key" "$@"
