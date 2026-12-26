#!/usr/bin/env bash
# New island pass: user-matched boat view; Esc returns to the real lawn.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if (($#==0)); then set -- 31; fi
exec bash "$here/run-cape.sh" "$@"
