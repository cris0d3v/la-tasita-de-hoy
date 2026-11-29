"""Lectura del snapshot del BCV. Nunca abre red: refresh() delega en core."""

# ! El cliente nunca consulta al BCV: solo lee la cache o invoca al descargador.

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

try:
    from .bcv_core import BcvError, read_snapshot, refresh
except ImportError:
    sibling = Path(__file__).with_name("bcv_core.py")
    root_core = Path(__file__).resolve().parents[2] / "core"
    source = sibling.parent if sibling.exists() else root_core
    sys.path.insert(0, str(source))
    from bcv_core import BcvError, read_snapshot, refresh  # noqa: E402


# * API publica: todas las funciones son de solo lectura salvo refresh().
def get_snapshot(cache_file: str | Path | None = None) -> dict[str, Any] | None:
    return read_snapshot(cache_file)


def get_rate(code: str, cache_file: str | Path | None = None) -> float | None:
    snapshot = get_snapshot(cache_file)
    return snapshot["rates"].get(code.upper()) if snapshot else None


def get_usd_rate(cache_file: str | Path | None = None) -> float | None:
    return get_rate("USD", cache_file)


def get_value_date(cache_file: str | Path | None = None) -> str | None:
    snapshot = get_snapshot(cache_file)
    return snapshot["valueDate"] if snapshot else None


def main(argv: list[str] | None = None) -> int:
    args = list(argv or sys.argv[1:])
    command = args[0] if args else "snapshot"
    try:
        if command == "refresh":
            result: Any = refresh()
        elif command in ("snapshot", "read"):
            result = get_snapshot()
        elif command == "rate":
            if len(args) < 2:
                print("uso: bcv_scraper.py rate USD|EUR|CNY|TRY|RUB", file=sys.stderr)
                return 2
            result = get_rate(args[1])
        elif command == "value-date":
            result = get_value_date()
        else:
            print("uso: bcv_scraper.py refresh|snapshot|rate CODIGO|value-date", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (BcvError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
