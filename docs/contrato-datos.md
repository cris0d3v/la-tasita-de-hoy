# Contrato de datos

Todas las APIs consumen el mismo archivo JSON. Está descrito en [`data/schema.json`](../data/schema.json) y un ejemplo completo en [`data/example-snapshot.json`](../data/example-snapshot.json).

```json
{
  "schemaVersion": 1,
  "source": "https://www.bcv.org.ve/",
  "fetchedAt": "2026-11-29T10:15:00-04:00",
  "valueDate": "2026-11-30",
  "currency": "VES",
  "unit": "Bs por unidad",
  "rates": {
    "USD": 928.5454,
    "EUR": 1016.30222575,
    "CNY": 139.55743593,
    "TRY": 18.28489566,
    "RUB": 11.31337678
  }
}
```

| Campo | Tipo | Regla |
| --- | --- | --- |
| `schemaVersion` | entero | Debe ser `1`. |
| `source` | string | Exactamente `https://www.bcv.org.ve/`. |
| `fetchedAt` | string | ISO 8601 con desplazamiento horario; momento de la descarga. |
| `valueDate` | string | `YYYY-MM-DD`; es la «Fecha Valor» del BCV, no la fecha de descarga. |
| `currency` | string | `VES`. |
| `unit` | string | `Bs por unidad`. |
| `rates` | objeto | Exactamente `USD`, `EUR`, `CNY`, `TRY`, `RUB`; cada valor numérico > 0. |

No se permiten propiedades adicionales (`additionalProperties: false`). Este es el contrato entre el descargador y los clientes; por eso cada API replica una validación mínima antes de devolver datos.

## Caché en disco

- Por defecto: `~/.bcv-scraper/cache/bcv-YYYY-MM-DD.json`, donde la fecha es el día de la consulta en `America/Caracas`.
- `BCV_CACHE_FILE` fija una ruta exacta y la usa tanto para leer como para escribir.
- `BCV_CACHE_DIR` cambia el directorio; se elige el último archivo `bcv-*.json` por orden de nombre.
- Si no hay archivo, `getSnapshot()` devuelve `null` (o el equivalente del lenguaje) en lugar de lanzar error.
- Si el archivo existe pero es ilegible o inválido, se lanza un error de validación.

## Estado del descargador

`~/.bcv-scraper/state.json` guarda:

| Clave | Significado |
| --- | --- |
| `lastAttemptDay` | Último día en que se intentó una consulta sin ventanas. |
| `lastRequestAt` | Marca de tiempo Unix del último GET, usada para `Crawl-delay`. |
| `lastError` / `lastErrorAt` | Último error y cuándo ocurrió. |
| `etag` / `lastModified` | Cabeceras de validación condicional. |
| `scheduleDay` / `completedSlots` / `lastAttemptSlot` / `scheduleTimes` | Control de ventanas horarias. |

El lock `~/.bcv-scraper/.lock` se crea con `O_CREAT | O_EXCL` y se elimina al terminar; si tiene más de 300 s se considera huérfano.

## Diferencia entre fecha valor y fecha de descarga

`fetchedAt` responde «cuándo consultamos»; `valueDate` responde «para qué fecha publica el BCV esa tasa». Las APIs devuelven `valueDate` en `getValueDate()`. El parser rechaza una fecha valor fuera de la ventana `[-7, +1]` días para no confundir el bloque histórico de 2019 con la tasa vigente.
