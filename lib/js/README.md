# la-tasita-de-hoy (JS / TypeScript)

Cliente ESM de solo lectura para el **Tipo de Cambio de Referencia** del BCV (USD, EUR, CNY, TRY, RUB y fecha valor).

No abre HTTP: lee el snapshot de `~/.bcv-scraper/cache/` y `refresh()` delega en el descargador externo, que mantiene la regla de una consulta diaria.

```js
import { getUsdRate, getSnapshot, refresh } from 'la-tasita-de-hoy';

console.log(getUsdRate());
const snapshot = getSnapshot();
```

Para `refresh()` define `BCV_CORE` o `BCV_FETCH_COMMAND`. Leer no necesita Python ni dependencias.

Licencia MIT. Repositorio: https://github.com/cris0d3v/la-tasita-de-hoy
