#!/usr/bin/env bash
# Independent avatar logs, including 21 in-run camera stops. Run jobs serially.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PYTHONPATH=tools:tools/hillside:tools/hamlets OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash visit-hamlets.sh --check
bash tools/hamlets/verify.sh
bash tools/hamlets/check.sh verify-visit hamlet_gate --harbor=gateexit --walk=kvisit
python tools/hamlets/audit/audit.py front-run sprints walk verify-visit from-gate --require46
cp tools/hamlets/audit/verified.json proof/hamlets/measure/verified.json
bash tools/hamlets/verify.sh other
bash tools/hamlets/photos.sh after
