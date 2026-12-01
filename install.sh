#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd -P)
USER_NAME=$(id -un)
[[ $(id -u) != 0 && "$ROOT" =~ ^/[a-zA-Z0-9_./-]+$ && "$HOME" =~ ^/[a-zA-Z0-9_./-]+$ ]] || { echo 'Run as non-root from a path without spaces or special characters'; exit 1; }
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
if [[ ${1:-} != --systemd ]]; then echo 'CLI installed; see README for dashboard creation and adoption.'; exit 0; fi
command -v systemctl >/dev/null
sudo -v
for p in /etc/systemd/system/infrastructure-noc.service /etc/systemd/system/infrastructure-noc.timer /etc/infrastructure-noc; do
  if sudo test -e "$p"; then echo "Existing installation: $p; refusing overwrite"; exit 1; fi
done
test -s "$HOME/.local/state/infrastructure-noc/sync/infrastructure-noc-preview.json"
read -rsp 'Home Assistant admin token: ' TOKEN; echo
test -n "$TOKEN"
sudo install -d -m 700 /etc/infrastructure-noc
sudo install -m 600 /dev/null /etc/infrastructure-noc/credentials
printf '%s' "$TOKEN" | sudo tee /etc/infrastructure-noc/credentials >/dev/null
unset TOKEN
sudo chmod 600 /etc/infrastructure-noc/credentials
sudo tee /etc/systemd/system/infrastructure-noc.service >/dev/null <<EOF
[Unit]
Description=Infrastructure NOC synchronization
Wants=network-online.target
After=network-online.target
[Service]
Type=oneshot
User=$USER_NAME
WorkingDirectory=$ROOT
Environment=HOME=$HOME
LoadCredential=ha_token:/etc/infrastructure-noc/credentials
ExecStart=/bin/sh -ec 'export HA_TOKEN=\$(cat "\$\$CREDENTIALS_DIRECTORY/ha_token"); test -n "\$\$HA_TOKEN"; exec "$ROOT/.venv/bin/python" "$ROOT/noc_sync.py" --apply'
TimeoutStartSec=120
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
UMask=0077
EOF
sudo tee /etc/systemd/system/infrastructure-noc.timer >/dev/null <<'EOF'
[Unit]
Description=Infrastructure NOC discovery every five minutes
[Timer]
OnBootSec=2min
OnUnitInactiveSec=5min
AccuracySec=15s
Unit=infrastructure-noc.service
[Install]
WantedBy=timers.target
EOF
sudo systemd-analyze verify /etc/systemd/system/infrastructure-noc.{service,timer}
sudo systemctl daemon-reload
sudo systemctl start infrastructure-noc.service
sudo systemctl enable --now infrastructure-noc.timer
