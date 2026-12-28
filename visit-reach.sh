#!/usr/bin/env bash
# N: enter the continuous south woodland from the public mountain path.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
key=${1:-midfork}
if (($#));then shift;fi
case "$key" in
 lasthouse|railentry|railforest|midfork|southreach|pinewood|basalt|cedarfan|woodbowl|kamometrail|railmirror|railyard|railfork|tentturn|railcamp|tents|underbrush|forestpool|poolcross|poolreturn|kamomecave|piratecove|piratecabin) ;;
 *) echo 'bash visit-reach.sh [lasthouse|midfork|southreach|cedarfan|railmirror|tentturn|tents|forestpool|kamomecave|piratecove|piratecabin]';exit 2;;
esac
if [[ ${1-} == --check-start ]];then
 exec bash run-summer-pockets.sh --engine-args --headless --fixed-fps 60 --audio-driver Dummy --script res://tests/verify_cape_start.gd -- "--harbor=$key"
fi
exec bash run-summer-pockets.sh -- "--harbor=$key" "$@"
