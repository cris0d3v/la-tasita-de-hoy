#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
dest="${1:-$HOME/.local/bin}"

mkdir -p "$dest"
cp "$repo/lib/bash/bcv-scraper.sh" "$repo/lib/bash/refresh.cmd" "$dest/"
chmod +x "$dest/bcv-scraper.sh"
echo "Instalado en: $dest"
