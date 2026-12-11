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
files=(tests/test_semantic_classification.py PORTABILITY.md docs/configurable-discovery.md tests/test_global_portability.py docs/security-validation-v140.md custom_components/infrastructure_noc/security.py tests/test_security_observability.py docs/security-observability.md noc.py noc_sync.py noc_config.py config.example.json requirements.txt README.md CHANGELOG.md SECURITY.md RELEASE_CHECKLIST.md LICENSE .gitignore install.sh uninstall.sh upgrade-existing.sh prepare-repo.sh tests/test_noc.py tests/test_noc_sync.py tests/test_quality.py tests/test_config.py .github/FUNDING.yml .github/workflows/validate.yml .github/workflows/release.yml hacs.json tests/test_native_engine.py tests/test_strategy.cjs .github/workflows/native.yml custom_components/infrastructure_noc/__init__.py custom_components/infrastructure_noc/config_flow.py custom_components/infrastructure_noc/engine.py custom_components/infrastructure_noc/filters.py custom_components/infrastructure_noc/manifest.json custom_components/infrastructure_noc/native.py custom_components/infrastructure_noc/strategy.js custom_components/infrastructure_noc/strings.json custom_components/infrastructure_noc/translations/de.json custom_components/infrastructure_noc/translations/en.json custom_components/infrastructure_noc/intelligence.py custom_components/infrastructure_noc/intelligence_cards.py custom_components/infrastructure_noc/incident_center.py tests/test_intelligence.py tests/test_intelligence_cards.py tests/test_incident_center.py tests/test_wan_dashboard.py docs/intelligence-discovery.md docs/intelligence-dashboard.md docs/incident-center.md custom_components/infrastructure_noc/registry_compat.py tests/test_registry_compat.py docs/native-registry-compatibility.md)
for f in "${files[@]}"; do
  if [[ -f "$DEST/$f" ]]; then mkdir -p "$BACKUP/$(dirname "$f")"; cp -p "$DEST/$f" "$BACKUP/$f"; fi
  mkdir -p "$DEST/$(dirname "$f")"
  cp -p "$SRC/$f" "$DEST/$f"
done
echo "Source backup: $BACKUP"
(cd "$DEST"; .venv/bin/python -m unittest discover -s tests -v; .venv/bin/python noc_sync.py)
echo 'Dry run completed. Timer remains paused until you explicitly restart it.'
