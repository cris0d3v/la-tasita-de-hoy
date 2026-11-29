"""Descarga unico del tipo de cambio del BCV: un GET por dia, o por ventana configurada."""

# ! Regla critica: una consulta por dia (America/Caracas) salvo ventanas explicitas. Sin --force ni reintentos.

from __future__ import annotations

import json
import os
import re
import ssl
import sys
import time
import urllib.request
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable, Iterator
from zoneinfo import ZoneInfo

SOURCE_URL = "https://www.bcv.org.ve/"
REPOSITORY_URL = "https://github.com/cris0d3v/BCV-SCRAPER"
SCHEMA_VERSION = 1
CURRENCIES = ("USD", "EUR", "CNY", "TRY", "RUB")
CRAWL_DELAY = 10
TIMEOUT = 15
MAX_BYTES = 2 * 1024 * 1024
LOCK_MAX_AGE = 300

try:
    CARACAS = ZoneInfo("America/Caracas")
except Exception:
    # ? Venezuela es UTC-4 fijo: fallback para Windows sin base de datos de zonas.
    CARACAS = timezone(timedelta(hours=-4), "America/Caracas")

HttpGet = Callable[[str, dict[str, str]], tuple[int, dict[str, str], bytes]]


class BcvError(Exception):
    pass


class ScheduleError(BcvError):
    pass


class FetchDisabled(BcvError):
    pass


class UpstreamError(BcvError):
    pass


class ParseError(BcvError):
    pass


class LockBusy(BcvError):
    pass


class NoSnapshot(BcvError):
    pass


def base_dir() -> Path:
    return Path(os.environ.get("BCV_CACHE_DIR", Path.home() / ".bcv-scraper")).expanduser()


def cache_dir() -> Path:
    return base_dir() / "cache"


def state_file() -> Path:
    return Path(os.environ.get("BCV_STATE_FILE", base_dir() / "state.json")).expanduser()


def lock_file() -> Path:
    return Path(os.environ.get("BCV_LOCK_FILE", base_dir() / ".lock")).expanduser()


def cache_file(day: str | None = None) -> Path:
    if os.environ.get("BCV_CACHE_FILE"):
        return Path(os.environ["BCV_CACHE_FILE"]).expanduser()
    day = day or datetime.now(CARACAS).date().isoformat()
    return cache_dir() / f"bcv-{day}.json"


def latest_cache_file() -> Path | None:
    if os.environ.get("BCV_CACHE_FILE"):
        return cache_file()
    files = sorted(cache_dir().glob("bcv-*.json"), reverse=True)
    return files[0] if files else None


def user_agent() -> str:
    contact = os.environ.get("BCV_CONTACT", "").strip()
    suffix = f"; contacto: {contact}" if contact else ""
    return f"la-tasita-de-hoy/{SCHEMA_VERSION}.0 (+{REPOSITORY_URL}{suffix})"


_TIME_RE = re.compile(r"([01]\d|2[0-3]):[0-5]\d")


def parse_schedule_times(value: str | None) -> tuple[str, ...]:
    """Devuelve ventanas HH:MM ordenadas; vacio conserva la regla de una consulta diaria."""
    if value is None or not value.strip():
        return ()
    try:
        raw = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ScheduleError(
            f"BCV_SCHEDULE_TIMES no es JSON valido: {exc.msg} (posicion {exc.pos})"
        ) from exc
    if not isinstance(raw, list):
        raise ScheduleError("BCV_SCHEDULE_TIMES debe ser un array JSON de horas HH:MM")
    if not raw:
        return ()
    slots: set[str] = set()
    for item in raw:
        if not isinstance(item, str) or not _TIME_RE.fullmatch(item):
            raise ScheduleError(
                f"BCV_SCHEDULE_TIMES contiene una hora invalida: {item!r}; usa HH:MM (00:00-23:59)"
            )
        slots.add(item)
    return tuple(sorted(slots))


def active_slot(moment: datetime, slots: tuple[str, ...]) -> str | None:
    """Ventana activa en America/Caracas: ultima hora configurada menor o igual a moment."""
    current = moment.strftime("%H:%M")
    return next((slot for slot in reversed(slots) if current >= slot), None)


def _record_error(state_path: Path, state: dict[str, Any], moment: datetime, message: str) -> None:
    state["lastError"] = message
    state["lastErrorAt"] = moment.isoformat()
    _write(state_path, state)


def _write(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp-{os.getpid()}")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _read_state(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return {}


@contextmanager
def _lock(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            try:
                age = time.time() - path.stat().st_mtime
            except FileNotFoundError:
                continue
            if age < LOCK_MAX_AGE:
                raise LockBusy(f"descarga en curso (lock con {int(age)}s)")
            path.unlink(missing_ok=True)
            continue
        try:
            os.write(fd, str(os.getpid()).encode("ascii"))
        finally:
            os.close(fd)
        try:
            yield
        finally:
            path.unlink(missing_ok=True)
        return
    raise LockBusy("no se pudo adquirir el lock")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        raise UpstreamError(f"redireccion bloqueada ({code}) -> {newurl}")


def _http_get(url: str, headers: dict[str, str]) -> tuple[int, dict[str, str], bytes]:
    opener = urllib.request.build_opener(
        _NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context())
    )
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with opener.open(request, timeout=TIMEOUT) as response:
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise UpstreamError("respuesta mayor a 2 MB")
            return (
                response.status,
                {key.lower(): value for key, value in response.headers.items()},
                body,
            )
    except UpstreamError:
        raise
    except Exception as exc:
        raise UpstreamError(f"fallo de red: {type(exc).__name__}: {exc}") from exc


_BLOCK_TAGS = {
    "article", "br", "div", "h1", "h2", "h3", "h4", "li", "p",
    "section", "span", "strong", "table", "td", "th", "tr",
}
_MONTHS = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11,
    "diciembre": 12,
}
_RATE_RE = re.compile(r"\b(USD|EUR|CNY|TRY|RUB)\b[\s:]*([0-9][0-9.,]*)")
_DATE_TEXT_RE = re.compile(
    r"Fecha\s+Valor\s*:\s*[^\n,]*,\s*(\d{1,2})\s+([A-Za-zÁÉÍÓÚáéíóú]+)\s+(\d{4})",
    re.IGNORECASE,
)
_DATE_NUMERIC_RE = re.compile(r"Fecha\s+Valor\s*:\s*(\d{1,2})/(\d{1,2})/(\d{4})", re.IGNORECASE)


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _isolate(html: str) -> str:
    # ? Delimitar el bloque evita leer el "Tipos de Cambio" obsoleto de 2019.
    parser = _Text()
    parser.feed(html)
    parser.close()
    lines = [line.strip() for line in "".join(parser.parts).splitlines()]
    start = next(
        (i for i, line in enumerate(lines) if line.casefold() == "tipo de cambio de referencia"),
        None,
    )
    if start is None:
        raise ParseError("no se encontro 'Tipo de Cambio de Referencia'")
    end = next(
        (
            i for i in range(start + 1, len(lines))
            if lines[i].casefold().startswith(
                ("tasas informativas del sistema bancario", "tipos de cambio")
            )
        ),
        min(start + 120, len(lines)),
    )
    return "\n".join(lines[start + 1:end])


def _number(raw: str) -> float:
    value = raw.strip()
    if "," in value and "." in value:
        value = value.replace(".", "").replace(",", ".")
    elif "," in value:
        value = value.replace(",", ".")
    elif value.count(".") > 1:
        value = value.replace(".", "")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ParseError(f"numero invalido: {raw!r}") from exc
    if not number.is_finite() or number <= 0:
        raise ParseError(f"numero fuera de rango: {raw!r}")
    return float(number)


def _value_date(block: str) -> str:
    match = _DATE_TEXT_RE.search(block)
    if match:
        day, month_name, year = match.groups()
        month = _MONTHS.get(month_name.casefold())
        if month is None:
            raise ParseError(f"mes desconocido: {month_name!r}")
    else:
        match = _DATE_NUMERIC_RE.search(block)
        if not match:
            raise ParseError("no se encontro 'Fecha Valor'")
        day, month, year = match.groups()
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError as exc:
        raise ParseError(f"fecha invalida: {exc}") from exc


def parse_snapshot(
    html: bytes, *, fetched_at: datetime | None = None, now: datetime | None = None
) -> dict[str, Any]:
    block = _isolate(html.decode("utf-8", errors="replace"))
    rates: dict[str, float] = {}
    for code, raw in _RATE_RE.findall(block):
        rates.setdefault(code, _number(raw))
    missing = set(CURRENCIES) - set(rates)
    if missing:
        raise ParseError(f"faltan divisas: {', '.join(sorted(missing))}")

    moment = fetched_at or now or datetime.now(CARACAS)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=CARACAS)
    snapshot = {
        "schemaVersion": SCHEMA_VERSION,
        "source": SOURCE_URL,
        "fetchedAt": moment.isoformat(),
        "valueDate": _value_date(block),
        "currency": "VES",
        "unit": "Bs por unidad",
        "rates": {code: rates[code] for code in CURRENCIES},
    }
    _check(snapshot, now=now, fresh=True)
    return snapshot


def _check(snapshot: Any, *, now: datetime | None = None, fresh: bool = False) -> None:
    if not isinstance(snapshot, dict):
        raise ParseError("el snapshot no es un objeto JSON")
    if snapshot.get("schemaVersion") != SCHEMA_VERSION or snapshot.get("source") != SOURCE_URL:
        raise ParseError("schemaVersion o source inesperados")
    rates = snapshot.get("rates")
    if not isinstance(rates, dict) or set(rates) != set(CURRENCIES):
        raise ParseError("las divisas esperadas son USD, EUR, CNY, TRY y RUB")
    for code, value in rates.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise ParseError(f"tasa invalida para {code}")
    value_date = snapshot.get("valueDate")
    if not isinstance(value_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value_date):
        raise ParseError("valueDate invalido")
    try:
        parsed = date.fromisoformat(value_date)
    except ValueError as exc:
        raise ParseError("valueDate invalido") from exc
    if fresh:
        delta = (parsed - (now or datetime.now(CARACAS)).date()).days
        if not -7 <= delta <= 1:
            raise ParseError(f"valueDate fuera de ventana: {value_date}")


def read_snapshot(path: str | Path | None = None) -> dict[str, Any] | None:
    target = Path(path).expanduser() if path else latest_cache_file()
    if target is None or not target.exists():
        return None
    try:
        snapshot = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise NoSnapshot(f"caché ilegible: {target}: {exc}") from exc
    _check(snapshot)
    return snapshot


# * Unico punto de red: todos los clientes delegan aqui.
def refresh(
    *,
    http_get: HttpGet | None = None,
    now: datetime | None = None,
    cache_file_path: str | Path | None = None,
    state_path: str | Path | None = None,
    lock_path: str | Path | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    moment = now or datetime.now(CARACAS)
    day = moment.date().isoformat()
    target = Path(cache_file_path).expanduser() if cache_file_path else cache_file(day)
    state_path = Path(state_path).expanduser() if state_path else state_file()
    lock_path = Path(lock_path).expanduser() if lock_path else lock_file()

    with _lock(lock_path):
        state = _read_state(state_path)
        try:
            slots = parse_schedule_times(os.environ.get("BCV_SCHEDULE_TIMES"))
        except ScheduleError as exc:
            _record_error(state_path, state, moment, str(exc))
            raise

        slot = active_slot(moment, slots) if slots else None
        if slots and slot is None:
            message = (
                "fuera de las ventanas de BCV_SCHEDULE_TIMES "
                f"({', '.join(slots)}); sin consulta"
            )
            _record_error(state_path, state, moment, message)
            raise FetchDisabled(message)

        if slots:
            if state.get("scheduleDay") != day:
                state["scheduleDay"] = day
                state["completedSlots"] = []
            state["scheduleTimes"] = list(slots)
            if slot in state.get("completedSlots", []):
                cached = read_snapshot(target)
                if cached is not None:
                    return cached
                raise FetchDisabled(
                    f"ya se consulto la ventana {slot} el {day}; sin reintentos"
                )
        elif state.get("lastAttemptDay") == day:
            cached = read_snapshot(target)
            if cached is not None:
                return cached
            raise FetchDisabled(f"ya se intento una consulta el {day}; sin reintentos")

        delay = CRAWL_DELAY - (time.time() - float(state.get("lastRequestAt", 0) or 0))
        if delay > 0:
            sleep(delay)

        headers = {
            "User-Agent": user_agent(),
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "es-VE,es;q=0.9",
        }
        if state.get("etag"):
            headers["If-None-Match"] = str(state["etag"])
        if state.get("lastModified"):
            headers["If-Modified-Since"] = str(state["lastModified"])

        error = None
        try:
            status, response_headers, body = (http_get or _http_get)(SOURCE_URL, headers)
            if status == 304:
                snapshot = read_snapshot(latest_cache_file() or target)
                if snapshot is None:
                    raise NoSnapshot("304 sin caché previa")
            elif status != 200:
                raise UpstreamError(f"HTTP {status}")
            else:
                snapshot = parse_snapshot(body, fetched_at=moment, now=moment)
                _write(target, snapshot)
                state["etag"] = response_headers.get("etag")
                state["lastModified"] = response_headers.get("last-modified")
        except Exception as exc:
            error = str(exc) if isinstance(exc, BcvError) else f"{type(exc).__name__}: {exc}"
            raise
        finally:
            state["lastAttemptDay"] = day
            state["lastRequestAt"] = time.time()
            state["lastError"] = error
            if slots:
                completed = state.setdefault("completedSlots", [])
                if slot not in completed:
                    completed.append(slot)
                state["scheduleDay"] = day
                state["lastAttemptSlot"] = slot
            _write(state_path, state)
        return snapshot


def main(argv: list[str] | None = None) -> int:
    args = list(argv or sys.argv[1:])
    command = args[0] if args else "read"
    try:
        if command == "refresh":
            result: Any = refresh()
        elif command == "read":
            result = read_snapshot()
        elif command == "rate":
            if len(args) < 2:
                print("uso: bcv_core.py rate USD|EUR|CNY|TRY|RUB", file=sys.stderr)
                return 2
            snapshot = read_snapshot()
            result = snapshot["rates"].get(args[1].upper()) if snapshot else None
        else:
            print("uso: bcv_core.py refresh|read|rate CODIGO", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except BcvError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
