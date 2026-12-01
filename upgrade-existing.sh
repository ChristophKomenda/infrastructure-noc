#!/usr/bin/env bash
set -euo pipefail
SRC=$(cd "$(dirname "$0")" && pwd)
DEST=${1:-$HOME/infrastructure-noc-v1.0.0}
[[ "$SRC" != "$(cd "$DEST" && pwd)" ]]
test -x "$DEST/.venv/bin/python"
test -f "$DEST/noc_sync.py"
(cd "$SRC"; "$DEST/.venv/bin/python" -m unittest discover -s tests -v)
sudo systemctl stop infrastructure-noc.timer infrastructure-noc.service
BACKUP=$(mktemp -d "$HOME/noc-source-backup.XXXXXXXX")
chmod 700 "$BACKUP"
files=(noc.py noc_sync.py noc_config.py config.example.json requirements.txt README.md CHANGELOG.md SECURITY.md RELEASE_CHECKLIST.md LICENSE .gitignore install.sh uninstall.sh upgrade-existing.sh prepare-repo.sh tests/test_noc.py tests/test_noc_sync.py tests/test_quality.py tests/test_config.py .github/FUNDING.yml .github/workflows/validate.yml .github/workflows/release.yml)
for f in "${files[@]}"; do
  if [[ -f "$DEST/$f" ]]; then mkdir -p "$BACKUP/$(dirname "$f")"; cp -p "$DEST/$f" "$BACKUP/$f"; fi
  mkdir -p "$DEST/$(dirname "$f")"
  cp -p "$SRC/$f" "$DEST/$f"
done
echo "Source backup: $BACKUP"
(cd "$DEST"; .venv/bin/python -m unittest discover -s tests -v; .venv/bin/python noc_sync.py)
echo 'Dry run completed. Timer remains paused until you explicitly restart it.'
