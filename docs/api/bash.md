# API Bash / cmd

Archivos: [`bcv-scraper.sh`](../../lib/bash/bcv-scraper.sh), [`install.sh`](../../lib/bash/install.sh) y [`refresh.cmd`](../../lib/bash/refresh.cmd) para Windows. No es un paquete: se sourcea el script o se copian las funciones.

```bash
source lib/bash/bcv-scraper.sh

snapshot=$(bcv_get_snapshot)      # JSON por stdout, vacío si no hay caché
usd=$(bcv_get_usd_rate)           # "928.5454"
eur=$(bcv_get_rate eur)           # código se convierte a mayúsculas
fecha=$(bcv_get_value_date)       # "2026-11-30"
actualizado=$(bcv_refresh)        # JSON tras delegar al descargador
```

## Funciones

```bash
bcv_python                  # elige BCV_PYTHON, python3 o python
bcv_cache_path              # ruta al último snapshot
bcv_core_path               # ruta a core/bcv_core.py (o BCV_CORE)
bcv_get_snapshot [archivo]  # imprime JSON
bcv_get_rate [codigo] [archivo]
bcv_get_usd_rate [archivo]
bcv_get_value_date [archivo]
bcv_refresh [archivo]
```

## Flujo del código

- La resolución de caché usa `BCV_CACHE_FILE`, `BCV_CACHE_DIR` o `$HOME/.bcv-scraper/cache` y un glob `bcv-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].json` con `sort -r | head -n 1`.
- La validación del snapshot se hace con un `python -c` embebido que comprueba `schemaVersion == 1` y `source` (para `bcv_get_snapshot`). `bcv_get_rate` y `bcv_get_value_date` solo extraen campos.
- `bcv_core_path()` sube 6 niveles desde el directorio del script; `BCV_CORE` lo sustituye.
- `bcv_refresh()` ejecuta `$BCV_FETCH_COMMAND` con `sh -c` si está definido; si no, `<bcv_python> <bcv_core_path> refresh` redirigiendo `stdout` a `/dev/null`. Después imprime `bcv_get_snapshot`.
- Todas las funciones devuelven texto por `stdout`; un código desconocido produce salida vacía. `refresh.cmd` ofrece el mismo flujo desde `cmd.exe`.

## Instalación

```bash
bash lib/bash/install.sh
bash lib/bash/install.sh "$HOME/mis-scripts"
```

## Notas

- Requiere Bash y Python 3 para parsear JSON; no hay dependencias de Bash además de/coreutils.
- `bcv_python` comprueba que el intérprete pueda ejecutar `python3 -c ''` antes de elegirlo.
- Es la API con menos validación: no comprueba las cinco tasas en cada lectura.
