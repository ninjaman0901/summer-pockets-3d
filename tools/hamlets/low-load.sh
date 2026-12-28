#!/usr/bin/env bash
# Apply an ephemeral CPU share to this QA job only. No system or app setting changes.
set -eu
if command -v systemd-run >/dev/null && [[ -d "/run/user/$(id -u)" ]];then
  exec systemd-run --user --scope --quiet -p CPUQuota="${CHECK_SHARE:-36}%" -p CPUQuotaPeriodSec=65ms "$@"
else
  exec "$@"
fi
