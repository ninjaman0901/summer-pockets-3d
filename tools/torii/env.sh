#!/usr/bin/env bash
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export BRANCH_K="${BRANCH_K:-$PWD/../Summer-Pockets-3D-P1-SchoolHamlets-Preview}"
export SEAWALL_FIELD_MODULE=${SEAWALL_FIELD_MODULE:-/tmp/Lmaster/contact.so}
export PYTHONPATH=tools:tools/torii OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
test -s "$SEAWALL_FIELD_MODULE" || { mkdir -p "$(dirname "$SEAWALL_FIELD_MODULE")"; g++ -std=c++17 -fPIC -O3 -shared tools/cape_intersections.cc -o "$SEAWALL_FIELD_MODULE"; }
