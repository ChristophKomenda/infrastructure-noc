#!/usr/bin/env bash
set -euo pipefail
[[ ${1:-} == --confirm ]] || { echo 'Usage: bash uninstall.sh --confirm (removes NOC systemd units and local credential; keeps dashboard, files and backups)'; exit 1; }
sudo systemctl disable --now infrastructure-noc.timer
sudo systemctl stop infrastructure-noc.service
sudo rm -f /etc/systemd/system/infrastructure-noc.{service,timer} /etc/infrastructure-noc/credentials
sudo rmdir /etc/infrastructure-noc 2>/dev/null || true
sudo systemctl daemon-reload
echo 'Dashboard and backups retained. Revoke dedicated HA token in your HA profile.'
