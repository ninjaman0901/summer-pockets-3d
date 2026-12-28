#!/usr/bin/env bash
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export AO_SOURCE="${AO_SOURCE:-$PWD/../Summer-Pockets-3D-P1-ToriiLane-Preview}"
export SEAWALL_FIELD_MODULE=${SEAWALL_FIELD_MODULE:-/tmp/aoM/query.so}
export PYTHONPATH=tools:tools/ao OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
test -s "$SEAWALL_FIELD_MODULE" || { mkdir -p "$(dirname "$SEAWALL_FIELD_MODULE")"; g++ -std=c++17 -fPIC -O3 -shared tools/cape_intersections.cc -o "$SEAWALL_FIELD_MODULE"; }
