#!/usr/bin/env bash
set -eu
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if (( $# > 1 )); then printf '一次只选一个起点。\n' >&2;exit 2;fi
case "${1:-middlelane}" in
 middlelane|bankfoot|pooldescent|slopepath|midfork|railmirror|railforest|railportal|inlandfan|fieldmargin|capewood|firgrove|eastfern|eastrow|twolots|foresthomes|ridgegate|gateinside|katoliving|katokura|lastbend|katofork|ridgewest) exec bash "$here/run-summer-pockets.sh" -- "--harbor=${1:-middlelane}" ;;
 pier) exec bash "$here/run-summer-pockets.sh" ;;
 --check) exec bash "$here/run-summer-pockets.sh" --check ;;
 -h|--help) printf '%s\n' 'J 版 · 输入 bash visit-hillside.sh 起点名，留空从校前中央巷出发。' '  middlelane 校前上排  ·  bankfoot 下排回望  ·  pooldescent 校门外' '  slopepath 从田边进林  ·  midfork 半山支径  ·  railmirror 镜杆前  ·  railforest 旧林路' '  inlandfan 连续林地  ·  fieldmargin 林田交界  ·  capewood 灯塔林入口  ·  firgrove / eastfern 灯塔林两翼' '  eastrow 林东三户  ·  twolots 林边转巷  ·  foresthomes 原林缘住区  ·  gateinside 加藤家门内  ·  lastbend 门外横巷  ·  ridgewest 后方山肩' '  pier 原下船点。WASD 走路，鼠标看方向，Shift 加速，M 查看步行图。' ;;
 *) printf '%s\n' '请用 bash visit-hillside.sh --help 查看可选起点。' >&2; exit 2 ;;
esac
