#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
case "${1:-middlelane}" in
 middlelane|gateexit|pooldescent|lowerlane|schoolfork|schoolwest|schooleast|schoolreturn|steps|bankfoot) exec bash "$here/run-summer-pockets.sh" -- "--harbor=${1:-middlelane}" ;;
 pier) exec bash "$here/run-summer-pockets.sh" ;;
 --check) exec bash "$here/run-summer-pockets.sh" --check ;;
 -h|--help) printf '%s\n' 'K · 校前三村 / 输入 bash visit-hamlets.sh 起点名。' '  gateexit 从校门内开始，按 E 开门，出门右转沿泳池外墙下行。' '  middlelane 默认高村主巷  ·  schoolfork 下坡看分岔' '  schoolwest 西支  ·  schooleast 东支  ·  schoolreturn 从东区回望' '  steps 西边横巷  ·  pooldescent 泳池外侧  ·  pier 原码头' '  WASD 移动，鼠标看方向，Shift 加速，M 查看步行图。' ;;
 *) printf '%s\n' '请用 bash visit-hamlets.sh --help 查看可选起点。' >&2; exit 2 ;;
esac
