#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
DEST=${1:-$HOME/infrastructure-noc-public-source}
[[ ! -e "$DEST" ]] || { echo 'Destination exists; refusing overwrite'; exit 1; }
mkdir -m 700 "$DEST"
files=(noc.py noc_sync.py noc_config.py config.example.json requirements.txt README.md CHANGELOG.md SECURITY.md RELEASE_CHECKLIST.md LICENSE .gitignore install.sh uninstall.sh upgrade-existing.sh prepare-repo.sh tests/test_noc.py tests/test_noc_sync.py tests/test_quality.py tests/test_config.py .github/FUNDING.yml .github/workflows/validate.yml .github/workflows/release.yml)
for f in "${files[@]}"; do mkdir -p "$DEST/$(dirname "$f")"; cp -p "$f" "$DEST/$f"; done
cd "$DEST"
python3 -m unittest discover -s tests -v
git init -b main
git add -- "${files[@]}"
git diff --cached --stat
git diff --cached --check
echo 'Review git diff --cached and LICENSE before commit/push. No local configuration, token, or backup was copied.'
