#!/usr/bin/env bash
# Local I-build launch points. Keeps existing walking controls and old default.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
where="${1:-hamletlook}"
case "$where" in
  hamletlook|eightdoors|orchard|capefield|capecrest|capetip|pooldescent|foresthomes|railportal|kamometrail|coastturn) ;;
  --check) exec bash "$here/run-summer-pockets.sh" --check ;;
  -h|--help) printf '%s\n' 'bash visit-west.sh [hamletlook|eightdoors|orchard|capefield|capecrest|capetip|pooldescent|foresthomes|railportal|kamometrail|coastturn]' 'WASD 移动，Shift 奔跑，M 展开步行图；出发点只是选择初始站位，进场后不会自动转移。';exit 0;;
  *) echo "请选择 visit-west.sh --help 中的起点。" >&2;exit 2 ;;
esac
if (( $# > 1 ));then echo '只接受一个起点。' >&2;exit 2;fi
exec bash "$here/run-summer-pockets.sh" -- "--harbor=$where"
