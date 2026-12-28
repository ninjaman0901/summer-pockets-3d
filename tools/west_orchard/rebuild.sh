#!/usr/bin/env bash
# Build and re-read a candidate in a fresh scratch directory. No game launch.
set -euo pipefail
if [ "$#" -lt 2 ] || [ "$#" -gt 4 ]; then
  printf 'Usage: bash %s PROJECT TRACE_DIR [GROUND_GLB [NEW_OUTPUT_UNDER_TMP]]\n' "$0" >&2
  exit 2
fi
here="$(cd -- "$(dirname -- "$0")" && pwd)"
project="$1"
trace="$2"
ground="${3:-$project/assets/village/ground.glb}"
out="${4:-$(mktemp -d /tmp/west-orchard.XXXXXXXX)/out}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1 PYTHONDONTWRITEBYTECODE=1
python -B "$here/build_orchard.py" "$project" "$ground" "$trace" "$out"
printf 'OK  %s\n' "$out"
sha256sum -- "$out/assets/village/WestOrchard.glb"
