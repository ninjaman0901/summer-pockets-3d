#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
case "${1:-arrival}" in
  arrival|gate|cove|boats|park|inlet|return|across|vacant|--check) exec bash "$here/run-cape.sh" "$@" ;;
  *) echo '用法：bash run-harbor.sh [arrival|gate|cove|boats|park|inlet|return|across|vacant]' >&2; exit 2 ;;
esac
