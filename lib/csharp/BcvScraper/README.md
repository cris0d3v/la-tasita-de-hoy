# la-tasita-de-hoy (C#)

Librería .NET 8 de solo lectura para el **Tipo de Cambio de Referencia** del BCV (USD, EUR, CNY, TRY, RUB y fecha valor).

El cliente no abre HTTP: lee el snapshot de `~/.bcv-scraper/cache/` y `Refresh()` delega en `core/bcv_core.py`, que mantiene la regla de una consulta diaria.

```csharp
using BcvScraper;

decimal? usd = Bcv.GetUsdRate();
BcvSnapshot? snapshot = Bcv.GetSnapshot();
BcvSnapshot actualizado = Bcv.Refresh();
```

Para `Refresh()` define `BCV_CORE` con la ruta al descargador, o `BCV_FETCH_COMMAND` con un comando propio. Leer no necesita Python.

Licencia MIT. Repositorio: https://github.com/cris0d3v/la-tasita-de-hoy
