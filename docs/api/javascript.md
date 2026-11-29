# API JS / TypeScript

Archivo: [`lib/js/index.js`](../../lib/js/index.js), tipos en [`lib/js/index.d.ts`](../../lib/js/index.d.ts). Paquete `la-tasita-de-hoy` 1.0.0, ESM, Node >= 20, sin dependencias.

```js
import { getSnapshot, getUsdRate, getRate, getValueDate, refresh, cachePath } from 'la-tasita-de-hoy';

const snapshot = getSnapshot();         // BcvSnapshot | null
const usd = getUsdRate();               // number | null
const cny = getRate('CNY');             // number | null
const fecha = getValueDate();           // string | null
const actualizado = refresh();          // BcvSnapshot (lanza si falla)
```

## Firmas exactas

```ts
type CurrencyCode = 'USD' | 'EUR' | 'CNY' | 'TRY' | 'RUB';

interface BcvSnapshot {
  schemaVersion: 1;
  source: 'https://www.bcv.org.ve/';
  fetchedAt: string;
  valueDate: string;
  currency: 'VES';
  unit: 'Bs por unidad';
  rates: Record<CurrencyCode, number>;
}

cachePath(): string | null
getSnapshot(file?: string | null): BcvSnapshot | null
getRate(code: CurrencyCode | string, file?: string | null): number | null
getUsdRate(file?: string | null): number | null
getValueDate(file?: string | null): string | null
refresh(): BcvSnapshot
```

## Flujo del código

- `cachePath()` usa `BCV_CACHE_FILE` si existe; si no, lista `BCV_CACHE_DIR` o `~/.bcv-scraper/cache`, filtra `^bcv-\d{4}-\d{2}-\d{2}\.json$`, ordena descendente y devuelve la primera ruta (o `null`).
- `check(snapshot)` exige `schemaVersion === 1`, la URL exacta y las cinco divisas con valor > 0.
- `getSnapshot(file)` resuelve la ruta con `resolve()`, comprueba `existsSync()` y hace `JSON.parse(readFileSync(path, 'utf8'))`.
- `corePath()` respeta `BCV_CORE`; si no, sube 6 niveles desde `dirname(fileURLToPath(import.meta.url))` buscando `core/bcv_core.py`.
- `refresh()`: si hay `BCV_FETCH_COMMAND`, lo ejecuta con `execSync(..., { stdio: 'pipe' })`; si no, ejecuta `<python> <core> refresh` con `execFileSync` (`BCV_PYTHON` o `python`/`python3` según plataforma). Después devuelve `getSnapshot()`.

## Instalación

```bash
npm install ./lib/js
```

El paquete publica `index.js`, `index.d.ts` y `README.md`. No incluye el descargador: para `refresh()` define `BCV_CORE` o `BCV_FETCH_COMMAND`.

## Notas

- `getRate('usd')` funciona porque aplica `String(code).toUpperCase()`.
- Un código desconocido devuelve `null` (`?? null`).
- No hay CLI propia; el descargador se invoca desde `refresh()`.
