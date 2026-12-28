#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export HILL_SOURCE=${HILL_SOURCE:-"$PWD/../Summer-Pockets-3D-P1-HillsideVillage-Preview"}
export SEAWALL_FIELD_MODULE=${SEAWALL_FIELD_MODULE:-/tmp/hamletsK/terrain.so}
export PYTHONPATH=tools:tools/hillside:tools/hamlets OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
[ -s "$SEAWALL_FIELD_MODULE" ] || { mkdir -p "$(dirname "$SEAWALL_FIELD_MODULE")"; g++ -std=c++17 -fPIC -O3 -shared tools/seawall_surface.cc -o "$SEAWALL_FIELD_MODULE"; }
p=proof/hamlets/logs
[ "${1:-}" = houses ] || nice -n 10 python tools/hamlets/ground_k.py >"$p/ground.log" 2>&1
nice -n 10 python -u tools/hamlets/build.py 2>&1 | tee "$p/build.log"
