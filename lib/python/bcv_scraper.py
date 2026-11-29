"""Lectura del snapshot del BCV. Nunca abre red: refresh() delega en core."""

# ! El cliente nunca consulta al BCV: solo lee la cache o invoca al descargador.

from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

SOURCE_URL = "https://www.bcv.org.ve/"
SCHEMA_VERSION = 1
CURRENCIES = ("USD", "EUR", "CNY", "TRY", "RUB")


class BcvError(Exception):
    pass


# ? La lectura no importa el core: asi el paquete pip funciona sin descargador.
def _cache_path(cache_file: str | Path | None) -> Path | None:
    if cache_file:
        return Path(cache_file).expanduser()
    configured = os.environ.get("BCV_CACHE_FILE")
    if configured:
        return Path(configured).expanduser()
    folder = os.environ.get("BCV_CACHE_DIR")
    directory = Path(folder).expanduser() if folder else Path.home() / ".bcv-scraper" / "cache"
    files = sorted(directory.glob("bcv-*.json"), reverse=True)
    return files[0] if files else None


def _check(snapshot: Any) -> None:
    if not isinstance(snapshot, dict):
        raise BcvError("el snapshot no es un objeto JSON")
    if snapshot.get("schemaVersion") != SCHEMA_VERSION or snapshot.get("source") != SOURCE_URL:
        raise BcvError("schemaVersion o source inesperados")
    rates = snapshot.get("rates")
    if not isinstance(rates, dict) or set(rates) != set(CURRENCIES):
        raise BcvError("las divisas esperadas son USD, EUR, CNY, TRY y RUB")
    for code, value in rates.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise BcvError(f"tasa invalida para {code}")
    value_date = snapshot.get("valueDate")
    if not isinstance(value_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value_date):
        raise BcvError("valueDate invalido")
    try:
        date.fromisoformat(value_date)
    except ValueError as exc:
        raise BcvError("valueDate invalido") from exc


def _core() -> Any:
    configured = os.environ.get("BCV_CORE")
    here = Path(__file__).resolve()
    candidates = [Path(configured).expanduser()] if configured else []
    candidates.append(here.with_name("bcv_core.py"))
    candidates.extend(parent / "core" / "bcv_core.py" for parent in (here.parent, *here.parents))
    candidates.extend(parent / "core" / "bcv_core.py" for parent in (Path.cwd().resolve(), *Path.cwd().resolve().parents))
    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen or not candidate.is_file():
            continue
        seen.add(candidate)
        spec = importlib.util.spec_from_file_location("bcv_core_deferred", candidate)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    raise BcvError("no se encontro core/bcv_core.py; define BCV_CORE")


# * API publica: todas las funciones son de solo lectura salvo refresh().
def get_snapshot(cache_file: str | Path | None = None) -> dict[str, Any] | None:
    target = _cache_path(cache_file)
    if target is None or not target.exists():
        return None
    try:
        snapshot = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BcvError(f"cache ilegible: {target}: {exc}") from exc
    _check(snapshot)
    return snapshot


def get_rate(code: str, cache_file: str | Path | None = None) -> float | None:
    snapshot = get_snapshot(cache_file)
    return snapshot["rates"].get(code.upper()) if snapshot else None


def get_usd_rate(cache_file: str | Path | None = None) -> float | None:
    return get_rate("USD", cache_file)


def get_value_date(cache_file: str | Path | None = None) -> str | None:
    snapshot = get_snapshot(cache_file)
    return snapshot["valueDate"] if snapshot else None


def refresh(**kwargs: Any) -> dict[str, Any]:
    try:
        return _core().refresh(**kwargs)
    except BcvError:
        raise
    except Exception as exc:
        raise BcvError(str(exc)) from exc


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
