#!/usr/bin/env bash
# Optional, walkable starting positions. Does not change the default arrival.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
usage() { printf '%s\n' 'Usage: bash visit-mainland.sh [west | shore | court | trail | bridge | shelf | mountain | climb | ridge | office | valley | village | bank] [--check]' '  west:  西侧旧街，沿两排灰瓦住宅进入村巷（默认）' '  shore: 南滩沙岸，从绳栏拐弯处走向海之家' '  court: 鸣濑家外院，从公路朝院门望去' '  trail: 环路旁看鱼牌，沿石墙与防风林前往岩台' '  bridge: 临海短桥，从近岸端顺着桥面望向钓台' '  shelf: 岛外缘岩台，从堤岸小径尽头走向海边' '  mountain: 林道登山口，从旧山路进山' '  climb: 第一段陡坡，沿山腰向上走过两个回头弯' '  ridge: 山顶草地前，朝大树出发' '  bank: 水库堤岸，沿栏杆看对岸山林' '  office: 役场附近，抬头看环路转入山脚' '  valley: 谷口路段，面向林坡与山肩' '  village: 林间岔口，沿坡回望聚落' '  --check: 仅测试该起点的落地和向前行走，完成后退出'; }
case "${1:-west}" in
    --help|-h) usage; exit 0 ;;
    west|shore|court|trail|bridge|shelf|mountain|climb|ridge|office|valley|village|bank) place="${1:-west}" ;;
    *) usage >&2; exit 2 ;;
esac
if (( $# > 2 )); then usage >&2; exit 2; fi
case "${2:-}" in
    --check) flags=(--headless --fixed-fps 60) ;;
    '') flags=() ;;
    *) usage >&2; exit 2 ;;
esac
exec bash "$here/run-summer-pockets.sh" --engine-args "${flags[@]}" --script res://tests/visit_mainland.gd -- "$place"
