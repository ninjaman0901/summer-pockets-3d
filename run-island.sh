#!/usr/bin/env bash
# Opt-in panoramic view in the same walkable island. F switches to the ground.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
usage() {
 printf '%s\n' 'Usage: bash run-island.sh [--check]' '  全岛俯览：鼠标转向，WASD 飞行，Shift 加速，空格 / Ctrl 升降。' '  V 回到全岛机位，F 落地（高空时退回最后的陆地），M 导览，H 拍照。' '  --check 仅测试整岛取景、移动、返回与普通步行，不打开窗口。'
}
if (( $# > 1 )); then usage >&2;exit 2;fi
case "${1:-}" in
 --help|-h) usage;exit 0 ;;
 --check) exec bash "$here/run-summer-pockets.sh" --engine-args --headless --fixed-fps 60 --script res://tests/verify_island_overview.gd -- --whole-island ;;
 '') exec bash "$here/run-summer-pockets.sh" -- --whole-island ;;
 *) usage >&2; exit 2 ;;
esac
