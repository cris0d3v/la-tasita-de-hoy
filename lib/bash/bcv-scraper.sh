#!/usr/bin/env bash

# ! Este cliente nunca consulta al BCV: solo lee cache; bcv_refresh delega en core.

bcv_python() {
  if [ -n "${BCV_PYTHON:-}" ]; then
    printf '%s' "$BCV_PYTHON"
  elif command -v python3 >/dev/null 2>&1 && python3 -c '' >/dev/null 2>&1; then
    printf 'python3'
  elif command -v python >/dev/null 2>&1 && python -c '' >/dev/null 2>&1; then
    printf 'python'
  else
    printf 'python3'
  fi
}

bcv_cache_path() {
  if [ -n "${BCV_CACHE_FILE:-}" ]; then
    printf '%s\n' "$BCV_CACHE_FILE"
    return
  fi
  dir="${BCV_CACHE_DIR:-$HOME/.bcv-scraper/cache}"
  [ -d "$dir" ] || return 0
  for file in "$dir"/bcv-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].json; do
    [ -f "$file" ] && printf '%s\n' "$file"
  done | sort -r | head -n 1
}

bcv_core_path() {
  if [ -n "${BCV_CORE:-}" ]; then
    printf '%s\n' "$BCV_CORE"
    return
  fi
  dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  for _ in 1 2 3 4 5 6; do
    candidate="$dir/core/bcv_core.py"
    if [ -f "$candidate" ]; then
      printf '%s\n' "$candidate"
      return
    fi
    dir="$(dirname "$dir")"
  done
  echo 'no se encontro core/bcv_core.py; define BCV_CORE' >&2
  return 1
}

bcv_get_snapshot() {
  file="${1:-$(bcv_cache_path)}"
  [ -n "$file" ] && [ -f "$file" ] || return 0
  "$(bcv_python)" -c '
import json, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
assert data["schemaVersion"] == 1 and data["source"] == "https://www.bcv.org.ve/"
print(json.dumps(data, ensure_ascii=False))
' "$file"
}

bcv_get_rate() {
  code="$(printf '%s' "${1:-USD}" | tr '[:lower:]' '[:upper:]')"
  file="${2:-$(bcv_cache_path)}"
  [ -n "$file" ] && [ -f "$file" ] || return 0
  "$(bcv_python)" -c '
import json, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
print(data["rates"].get(sys.argv[2], ""))
' "$file" "$code"
}

bcv_get_usd_rate() {
  bcv_get_rate USD "${1:-}"
}

bcv_get_value_date() {
  file="${1:-$(bcv_cache_path)}"
  [ -n "$file" ] && [ -f "$file" ] || return 0
  "$(bcv_python)" -c '
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["valueDate"])
' "$file"
}

bcv_refresh() {
  if [ -n "${BCV_FETCH_COMMAND:-}" ]; then
    sh -c "$BCV_FETCH_COMMAND" >/dev/null || return 1
  else
    "$(bcv_python)" "$(bcv_core_path)" refresh >/dev/null || return 1
  fi
  bcv_get_snapshot "${1:-}"
}
