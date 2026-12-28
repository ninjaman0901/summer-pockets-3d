#!/usr/bin/env bash
# Optional repeatable D-playback suite. Serial to avoid competing for GPU.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
unset KATO_TRACE
bash run-summer-pockets.sh --check
check() {
  local script=$1; shift
  nice -n 12 bash run-summer-pockets.sh --engine-args --headless --audio-driver Dummy --fixed-fps 60 --script "res://tests/verify_$script.gd" -- "$@"
}
check terrace_walk
check terrace_walk --sprint
check terrace_walk --sprint --branches
check terrace_walk --sprint --old-west
check kura_turn
check live_stoops
check kato_links
check site_loops
check entry_book
if [[ -d ../Summer-Pockets-3D-P1-NaturalWalk-Preview ]]; then
  python3 -B tools/check_harbor_terrace.py ../Summer-Pockets-3D-P1-NaturalWalk-Preview
fi
if [[ "${1:-}" == "--extended" ]]; then
  check mountain_walk
  check natural_banks --harbor=weirwest
  check natural_forest --harbor=railforest --sprint
  check perimeter --harbor=quay
  check perimeter --harbor=quay --reverse
fi
