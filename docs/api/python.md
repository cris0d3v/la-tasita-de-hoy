# API Python

Archivo: [`lib/python/bcv_scraper.py`](../../lib/python/bcv_scraper.py). Paquete: `la-tasita-de-hoy` 0.1.0 (`pyproject.toml`, módulo `bcv_scraper`), Python >= 3.10, solo stdlib.

```python
from bcv_scraper import get_snapshot, get_rate, get_usd_rate, get_value_date, refresh

snapshot = get_snapshot()          # dict | None
usd = get_usd_rate()               # float | None
eur = get_rate("eur")              # convierte a mayúsculas
fecha = get_value_date()           # "YYYY-MM-DD" | None
snapshot = refresh()               # dict, delega en core
```

## Firmas exactas

```python
get_snapshot(cache_file: str | Path | None = None) -> dict[str, Any] | None
get_rate(code: str, cache_file: str | Path | None = None) -> float | None
get_usd_rate(cache_file: str | Path | None = None) -> float | None
get_value_date(cache_file: str | Path | None = None) -> str | None
refresh(**kwargs: Any) -> dict[str, Any]
```

## Flujo del código

- `_cache_path(cache_file)` prioriza el argumento, luego `BCV_CACHE_FILE`, luego `BCV_CACHE_DIR` y por último `~/.bcv-scraper/cache`, eligiendo el último `bcv-*.json` ordenado por nombre.
- `_check(snapshot)` valida `schemaVersion == 1`, `source`, las cinco divisas > 0 y `valueDate` con formato `YYYY-MM-DD` y fecha válida.
- `_core()` es el único sitio que importa el descargador, y lo hace de forma diferida con `importlib.util.spec_from_file_location("bcv_core_deferred", candidate)`. Prueba `BCV_CORE`, `bcv_core.py` junto al módulo, `core/bcv_core.py` en los padres del módulo y en los padres del directorio de trabajo. Si no lo encuentra: `BcvError("no se encontro core/bcv_core.py; define BCV_CORE")`.
- `refresh(**kwargs)` llama a `_core().refresh(**kwargs)`; por eso puede recibir `now`, `http_get`, `cache_file_path`, `state_path`, `lock_path` o `sleep` directamente. Es el único cliente que hace *in-process* delegation; los demás lanzan un subproceso.

## CLI

```bash
python lib/python/bcv_scraper.py refresh
python lib/python/bcv_scraper.py snapshot   # también "read"
python lib/python/bcv_scraper.py rate USD
python lib/python/bcv_scraper.py value-date
```

## Instalación

```bash
python -m pip install ./lib/python
```

Para copiar a mano hacen falta **dos** archivos juntos: `bcv_core.py` y `bcv_scraper.py`. Con pip, leer no necesita el core; `refresh()` sí lo busca por `BCV_CORE` o en un `core/bcv_core.py` por encima del proyecto.

## Notas

- Leer no importa `bcv_core`, así que el paquete pip funciona sin el descargador.
- `get_rate("XXX")` devuelve `None`, nunca lanza.
- Un snapshot corrupto lanza `BcvError("cache ilegible: ...")`.
