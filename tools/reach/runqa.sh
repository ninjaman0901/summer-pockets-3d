#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/../.."
export J_ROOT=$PWD/proof/reach CHECK_SHARE=168
fail=0
check(){ bash tools/hamlets/check.sh "$@" || fail=$((fail+1)); }
walk(){ local n=$1 key=$2 phase=$3;shift 3;check "$n" hillside --harbor="$key" --walk="$phase" "$@"; }
case "${1:-}" in
  early)
   walk neck southreach southern --sprint
   walk ramble southreach woodloops --sprint
   walk evening lasthouse lasthouse --sprint
   walk pond tentturn campwater --sprint
   walk pondside poolcross pondcross --sprint
   ;;
  full)
   walk morning lasthouse lasthouse
   walk supper lasthouse longcamp --sprint
   walk commute lasthouse lastportal --sprint
   walk glades southreach woodloops --reverse
   walk waterside tentturn campwater --reverse
   walk waterwide poolcross pondcross --reverse
   ;;
  older)
   check globe coast_atlas
   check ao hillside --harbor=aotrail --walk=aofull --sprint
   check quay hillside --walk=piercove --sprint
   check school hamlet_gate --harbor=gateexit --walk=kvisit
   check luggage torii_lane --harbor=bayfork --sprint
   check tower live_beacon --harbor=towerfoot
   check club hideout_bank
   ;;
  starts)
   for k in midfork lasthouse southreach pinewood basalt cedarfan woodbowl kamometrail railmirror railfork tentturn railcamp tents underbrush forestpool poolcross poolreturn kamomecave piratecove piratecabin; do
    bash tools/hamlets/low-load.sh nice -n14 taskset -c 1-3 timeout 115 bash visit-reach.sh "$k" --check-start >"$J_ROOT/logs/entry-$k.log" 2>&1 || { grep -E 'ERROR|FAIL|SCRIPT' "$J_ROOT/logs/entry-$k.log" |head; fail=$((fail+1)); }
    tail -1 "$J_ROOT/logs/entry-$k.log"
   done
   bash run-summer-pockets.sh --check
   ;;
esac
exit "$fail"
