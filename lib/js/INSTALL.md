# Instalar el cliente JS / TypeScript

No hay paquete publicado en npm: se instala desde la ruta local del repo.

```bash
cd mi-app
npm install ../BCV-SCRAPER/lib/js
```

El paquete incluye `index.js`, `index.d.ts` y los tipos en `exports`, así que funciona en JS y TS sin configuración extra.

```js
import { getUsdRate, refresh } from 'la-tasita-de-hoy';

console.log(getUsdRate());
refresh();
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` (ruta a `core/bcv_core.py`) o `BCV_FETCH_COMMAND`.

```bash
npm uninstall la-tasita-de-hoy
```
