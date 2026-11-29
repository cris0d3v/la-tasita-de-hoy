#!/usr/bin/env bash
set -eu

here="$(cd "$(dirname "$0")" && pwd)"
. "$here/../bcv-scraper.sh"

fixture="$here/../../../data/example-snapshot.json"

[ "$(bcv_get_value_date "$fixture")" = "2026-11-30" ]
[ "$(bcv_get_rate usd "$fixture")" = "928.5454" ]
[ "$(bcv_get_usd_rate "$fixture")" = "928.5454" ]
[ -z "$(bcv_get_rate XXX "$fixture")" ]

BCV_CACHE_FILE="$fixture" BCV_FETCH_COMMAND=true bcv_refresh >/dev/null

echo "Bash OK"
