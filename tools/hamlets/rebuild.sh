#!/usr/bin/env bash
# Authoring only. Ship .glb files and configs; launch requires neither J nor Python.
set -euo pipefail
cd "$(dirname "$0")/../.."
export HILL_SOURCE=${HILL_SOURCE:-"$PWD/../Summer-Pockets-3D-P1-HillsideVillage-Preview"}
[[ -s "$HILL_SOURCE/proof/hillside/measure/facades.json" || -s "$HILL_SOURCE/assets/village/SchoolApproach.glb" ]] || { echo 'Specify HILL_SOURCE: the untouched J source directory.' >&2; exit 1; }
[[ "$PWD" != "$(cd "$HILL_SOURCE" && pwd -P)" && -f visit-hamlets.sh ]] || { echo 'Only rebuild inside a K workspace, never J.' >&2; exit 1; }
export SEAWALL_FIELD_MODULE=${SEAWALL_FIELD_MODULE:-/tmp/hamletsK/terrain.so}
export PYTHONPATH=tools:tools/hillside:tools/hamlets OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p proof/hamlets/{maps,logs,measure}
bash tools/hamlets/bake.sh
for part in details interface runplans witness survey map_k; do
  nice -n 14 python "tools/hamlets/$part.py" | tee "proof/hamlets/logs/$part.log"
done
bash tools/hamlets/import.sh
bash visit-hamlets.sh --check
