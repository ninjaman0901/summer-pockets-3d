#!/usr/bin/env bash
# Rolling VillageWeave preview. No --harbor key for a normal arrival on foot.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
key=${1:-oshop}
if (($#));then shift;fi
case "$key" in
 ferry) exec bash run-summer-pockets.sh -- "$@" ;;
 reservoir|basinfork|oshop|shopdoor|ohomes|owall|oweave|ogarden|ohigh|bayfork|ofold|oedge|oaprons|okrise|gateexit|oinland|osaddle|northpier) ;;
 *) echo 'bash visit-weave.sh [oshop|ferry|basinfork|reservoir|bayfork|ohomes|owall|oweave|ogarden|ohigh|ofold|oaprons|okrise|gateexit|northpier]';exit 2;;
esac
if [[ ${1-} == --check-start ]];then
 exec bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --audio-driver Dummy --script res://tests/verify_cape_start.gd -- "--harbor=$key"
fi
exec bash run-summer-pockets.sh -- "--harbor=$key" "$@"
