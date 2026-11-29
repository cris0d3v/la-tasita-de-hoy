# Instalar el cliente Python

Desde la raíz del repo (no hay paquete publicado en PyPI):

```bash
python -m pip install ./lib/python
```

En un proyecto ya instalado, apunta también al descargador si quieres `refresh()`:

```bash
set BCV_CORE=C:\ruta\a\BCV-SCRAPER\core\bcv_core.py   :: cmd de Windows
$env:BCV_CORE = 'C:\ruta\a\BCV-SCRAPER\core\bcv_core.py'  # PowerShell
export BCV_CORE=/ruta/a/BCV-SCRAPER/core/bcv_core.py  # Bash
```

Uso:

```python
from bcv_scraper import get_snapshot, get_rate, get_usd_rate, get_value_date, refresh

print(get_usd_rate())
refresh()
```

Leer no necesita el core ni Python del repo. `refresh()` lo busca en `BCV_CORE`, junto al módulo o en un `core/bcv_core.py` por encima del directorio actual.

Desinstalar: `python -m pip uninstall bcv-scraper-client`.
