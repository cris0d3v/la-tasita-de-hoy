# la-tasita-de-hoy (Python)

Cliente Python de solo lectura para el **Tipo de Cambio de Referencia** del BCV (USD, EUR, CNY, TRY, RUB y fecha valor).

No abre HTTP: lee `~/.bcv-scraper/cache/` y `refresh()` delega en `core/bcv_core.py`, que aplica la regla de una consulta diaria.

```python
from bcv_scraper import get_snapshot, get_usd_rate, refresh

print(get_usd_rate())
snapshot = refresh()
```

Para `refresh()` define `BCV_CORE` o `BCV_FETCH_COMMAND`. Leer no necesita Python adicional ni dependencias.

Licencia MIT. Repositorio: https://github.com/cris0d3v/la-tasita-de-hoy
