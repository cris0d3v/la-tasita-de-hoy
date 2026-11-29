# BCV-SCRAPER

Librería para leer el **Tipo de Cambio de Referencia** publicado por el Banco Central de Venezuela (USD, EUR, CNY, TRY, RUB + `Fecha Valor`).

## Regla de oro: una sola consulta al día

Hay **un único componente con acceso a red**: `core/bcv_core.py` (Python 3.10+, solo biblioteca estándar). Descarga la portada del BCV como máximo **una vez por día** (fecha de `America/Caracas`) y guarda un snapshot JSON. El resto de lenguajes **solo leen ese JSON**: no hacen HTTP. Si un cliente quiere actualizar, invoca al descargador, que aplica el mismo límite.

No existe opción `--force`: ni siquiera un fallo provoca un segundo intento el mismo día.

### Cumplimiento y seguridad

- `robots.txt` del BCV permite la raíz y pide `Crawl-delay: 10`. Solo se solicita `https://www.bcv.org.ve/`.
- `User-Agent` honesto y verificable, nunca suplantación de navegador ni de persona:
  `BCV-SCRAPER/1.0 (+https://github.com/cris0d3v/BCV-SCRAPER; contacto: <BCV_CONTACT>)`
- Sin cookies, sin login, sin rotación de IP, sin evasión anti-bot, sin ejecución de JavaScript.
- Timeout de 15 s, límite de 2 MB, HTTPS con verificación de certificado.
- Ante `403`, `429` o `5xx`: se detiene, conserva la caché anterior y reporta el error. Sin reintentos agresivos.
- Lock de archivo atómico y escritura de caché con `tmp` + `rename`.
- Se guardan solo los datos parseados, nunca el HTML crudo.
- **Aviso:** esto reduce la carga al mínimo, pero no sustituye la autorización del BCV. Revisa sus Términos y Condiciones antes de usar los datos en producción; el proyecto no está afiliado al BCV.

## Datos

Esquema: [`data/schema.json`](data/schema.json). Ejemplo: [`data/example-snapshot.json`](data/example-snapshot.json).

```json
{
  "schemaVersion": 1,
  "source": "https://www.bcv.org.ve/",
  "fetchedAt": "2026-11-29T10:15:00-04:00",
  "valueDate": "2026-11-30",
  "currency": "VES",
  "unit": "Bs por unidad",
  "rates": { "USD": 928.5454, "EUR": 1016.30222575, "CNY": 139.55743593, "TRY": 18.28489566, "RUB": 11.31337678 }
}
```

> La portada del BCV contiene también un bloque «Tipos de Cambio» con fecha 15/05/2019. El parser ignora ese bloque y valida que `valueDate` esté cerca del día de la consulta.

## Dónde vive la caché

Por defecto: `~/.bcv-scraper/cache/bcv-YYYY-MM-DD.json` (el nombre usa el día de la consulta en `America/Caracas`). El estado (`state.json`, con `lastAttemptDay`, ETag y último error) y el lock viven en `~/.bcv-scraper/`.

Variables de entorno:

| Variable | Uso |
|---|---|
| `BCV_CACHE_FILE` | Ruta exacta al snapshot (útil al empaquetar la librería). |
| `BCV_CACHE_DIR` | Directorio de caché alterno. |
| `BCV_PYTHON` | Intérprete para `refresh()` (por defecto `python3` en Linux/macOS, `python` en Windows). |
| `BCV_CORE` | Ruta a `core/bcv_core.py` si el cliente no la encuentra caminando hacia arriba. |
| `BCV_FETCH_COMMAND` | Comando alternativo de actualización, para instalaciones empaquetadas. |
| `BCV_CONTACT` | Email o URL de contacto incluido en el `User-Agent`. |

## Ramas (revisión por lenguaje)

Cada rama parte de la anterior; el diff de cada una contiene solo su propio código.

| Rama | Contenido |
|---|---|
| `setup/contrato-datos` | Este README, esquema, fixture HTML y `.gitignore`. |
| `core/python` | Descargador único + librería Python + tests. |
| `lib/js` | Cliente Node 20+ (ESM, sin dependencias). |
| `lib/typescript` | Declaraciones `.d.ts` y comprobación estricta de tipos. |
| `lib/csharp` | Cliente .NET 8 (`System.Text.Json`, sin paquetes). |
| `lib/java` | Cliente Java 17 (sin dependencias externas). |
| `lib/kotlin` | Cliente Kotlin (sin dependencias externas). |
| `lib/powershell` | Módulo PowerShell 7 (`ConvertFrom-Json`). |
| `lib/bash-cmd` | Funciones Bash + `refresh.cmd` para Windows. |
| `lib/rust` | Cliente Rust con `serde_json` (no verificado: sin `cargo` local). |
| `lib/go` | Cliente Go con `encoding/json` (no verificado: sin `go` local). |

## API (uniforme en todos los lenguajes)

- `getSnapshot()` → snapshot del día, o `null` si no hay caché.
- `getRate(código)` → `number` o `null`.
- `getUsdRate()` → atajo para `getRate("USD")`.
- `getValueDate()` → `YYYY-MM-DD` o `null`.
- `refresh()` → invoca al descargador; nunca abre una conexión desde el cliente.

## Pruebas

Cada rama incluye sus pruebas. La fixture `tests/fixtures/bcv_home_2026-11-30.html` reproduce la portada, incluido el bloque obsoleto de 2019, para verificar el parser sin consultar al BCV.
