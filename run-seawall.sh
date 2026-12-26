#!/usr/bin/env bash
# No parameters: open on the walkable promenade, not an optical view.
set -euo pipefail
cd "$(dirname -- "$0")"
if (($#==0)); then set -- 26; fi
exec bash run-cape.sh "$@"
