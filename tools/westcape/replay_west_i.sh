#!/bin/bash
# Read only inputs. The output must be a NEW folder in /tmp.
set -euo pipefail
if (( $# < 3 )); then
  printf 'usage: bash %s H_PROJECT /path/to/H/ground.glb /tmp/NEW [--contract ...] [--coast ...] [--wall ...]\n' "$0" >&2
  exit 2
fi
K=$(cd -- "$(dirname -- "$0")" && pwd)
export PYTHONDONTWRITEBYTECODE=1
python3 -B "$K/west_headland_i.py" "$@"
python3 -B "$K/west_headland_sections.py" "$1" "$3"
if [[ ${WEST_MAP:-1} == 1 ]]; then
  MPLCONFIGDIR="$3/.mpl" python3 -B "$K/west_headland_map.py" "$1" "$2" "$3"
fi
