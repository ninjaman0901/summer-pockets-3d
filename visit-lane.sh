#!/usr/bin/env bash
# L: launch at the first high-street view; never edits K.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
key=${1:-lane}
if (($#));then shift;fi
case "$key" in
 lane|alley|lanerear|slope|uphill|eastbank|westbank|mirror|bend|quay|bayfork|junction) ;;
 *) echo 'bash visit-lane.sh [lane|alley|lanerear|slope|uphill|eastbank|westbank|mirror|bend|quay|bayfork|junction]';exit 2;;
esac
if [[ ${1-} == --check-start ]];then
 exec bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --audio-driver Dummy --script res://tests/verify_cape_start.gd -- "--harbor=$key"
fi
exec bash run-summer-pockets.sh -- "--harbor=$key" "$@"
