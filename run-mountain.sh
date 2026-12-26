#!/usr/bin/env bash
# Direct start at the foot of the mountain. The default port launcher is unchanged.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec bash "$here/visit-mainland.sh" mountain "$@"
