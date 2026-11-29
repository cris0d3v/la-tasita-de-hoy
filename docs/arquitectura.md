# Arquitectura

## Componentes

| Zona | Archivos | Responsabilidad |
| --- | --- | --- |
| Descargador único | [`core/bcv_core.py`](../core/bcv_core.py) | Único código con acceso a red. Descarga la portada del BCV, parsea, valida, escribe el snapshot y el estado, y aplica la política de consultas. |
| Contrato de datos | [`data/schema.json`](../data/schema.json), [`data/example-snapshot.json`](../data/example-snapshot.json) | Esquema JSON Schema draft 2020-12 y fixture usada por pruebas y por la web. |
| Clientes | `lib/<lenguaje>/` | Solo leen la caché. `refresh()` delega en el descargador; nunca abren HTTP por sí mismos. |
| Web | [`web/`](../web) | Sitio estático Astro que muestra el snapshot leído en tiempo de build o el ejemplo. No consulta al BCV. |
| Pruebas | [`tests/`](../tests) y `lib/<lenguaje>/tests/` | Verifican parser, caché y APIs con fixtures locales. |
| Documentación | `docs/` (esta carpeta) | Arquitectura, contrato y guía por API. |

## Flujo de una actualización

1. Un cliente llama a `refresh()` (o al comando equivalente).
2. El cliente **no** construye una petición HTTP: ejecuta `BCV_FETCH_COMMAND` si existe; si no, invoca `<BCV_PYTHON> <BCV_CORE> refresh`. `BCV_CORE` se deduce buscando `core/bcv_core.py` hacia arriba desde la carpeta del cliente, del módulo o del directorio de trabajo (según el lenguaje).
3. `bcv_core.refresh()` adquiere un lock atómico (`~/.bcv-scraper/.lock`, caduca a los 300 s), lee `state.json` y decide:
   - Sin `BCV_SCHEDULE_TIMES`: como máximo **una consulta por día** (`America/Caracas`); si `lastAttemptDay` es hoy y hay snapshot, lo devuelve.
   - Con `BCV_SCHEDULE_TIMES` (`["12:00", "16:30"]`): la ventana activa es la última hora configurada <= ahora; cada ventana se ejecuta una sola vez por día (`scheduleDay` + `completedSlots`). Fuera de ventanas lanza `FetchDisabled`.
4. Respeta `Crawl-delay: 10` usando `lastRequestAt`; envía `User-Agent` honesto, `Accept` y `Accept-Language`, y `If-None-Match` / `If-Modified-Since` si hay `etag` / `lastModified`.
5. Si responde `304`, reutiliza el snapshot anterior; si responde `200`, parsea y escribe con `tmp` + `os.replace`. Si hay `403`, `429`, `5xx`, redirección, timeout o >2 MB, lanza error, conserva la caché anterior y registra `lastError` en el estado. **No hay `--force` ni reintentos agresivos.**
6. El cliente vuelve a leer el snapshot y lo devuelve. Si no hay snapshot tras la llamada, error.

## Flujo de una lectura

`getSnapshot()` → resolver ruta → `JSON.parse` → validar → devolver objeto o `null`/equivalente. `getRate()` y `getValueDate()` son derivados de `getSnapshot()`. Leer no necesita Python, red ni permisos de escritura.

## Parámetros del descargador

En `core/bcv_core.py`: `SOURCE_URL = https://www.bcv.org.ve/`, `SCHEMA_VERSION = 1`, `CURRENCIES = USD, EUR, CNY, TRY, RUB`, `CRAWL_DELAY = 10`, `TIMEOUT = 15`, `MAX_BYTES = 2 MB`, `LOCK_MAX_AGE = 300`. Zona horaria `America/Caracas` con fallback UTC-4 si el sistema no tiene base de zonas.

Firma interna: `refresh(*, http_get=None, now=None, cache_file_path=None, state_path=None, lock_path=None, sleep=time.sleep)`. `http_get` y `sleep` son inyectables para probar sin red. Excepciones: `BcvError`, `ScheduleError`, `FetchDisabled`, `UpstreamError`, `ParseError`, `LockBusy`, `NoSnapshot`.

### Parseo

- `_Text` convierte etiquetas de bloque en saltos de línea antes de aplicar regex.
- `_isolate()` recorta desde `Tipo de Cambio de Referencia` hasta `Tasas informativas del sistema bancario` o `Tipos de cambio` (máx. 120 líneas). Esto evita el bloque obsoleto con fecha 15/05/2019.
- `_number()` normaliza separadores (`1.234,56`, `1,234.56`, `1.234.567`) con `Decimal` y exige valor finito > 0.
- `_value_date()` acepta `Fecha Valor : 30 Noviembre 2026` y `Fecha Valor : 30/11/2026`.
- `_check(..., fresh=True)` exige que `valueDate` esté entre -7 y +1 días respecto a la consulta.

## Variables de entorno

| Variable | Uso |
| --- | --- |
| `BCV_CACHE_FILE` | Ruta exacta al snapshot; sustituye el directorio y el nombre por día. |
| `BCV_CACHE_DIR` | Directorio de caché alterno (por defecto `~/.bcv-scraper/cache`). |
| `BCV_STATE_FILE` / `BCV_LOCK_FILE` | Estado y lock alternos (por defecto dentro de `~/.bcv-scraper/`). |
| `BCV_SCHEDULE_TIMES` | Array JSON de horas `HH:MM` en `America/Caracas`. Si se omite, una consulta diaria. |
| `BCV_PYTHON` | Intérprete para `refresh()` (`python3` en Linux/macOS, `python` en Windows). |
| `BCV_CORE` | Ruta a `core/bcv_core.py` cuando el cliente está instalado fuera del repo. |
| `BCV_FETCH_COMMAND` | Comando de actualización alternativo; reemplaza por completo la invocación de Python. |
| `BCV_CONTACT` | Email o URL incluido en el `User-Agent`. |

El repositorio mantiene `~/.bcv-scraper/` por compatibilidad con el diseño original, aunque el nombre del proyecto ya es `la-tasita-de-hoy`.

## La web

`web/src/pages/index.astro` lee en tiempo de build `BCV_CACHE_FILE` o el último `bcv-*.json` de `BCV_CACHE_DIR`; si no hay nada, usa `data/example-snapshot.json`. Pasa el resultado a `RatesSection`. El resto de secciones son componentes Astro en `web/src/components/`:

- `Navbar`, `Footer`: navegación y enlaces base-aware mediante `withBase`.
- `Hero`, `SectionHeading`: cabecera con dithering del BCV y encabezados de sección.
- `RatesSection`: tablero de tasas (gris + semáforo) y fecha valor.
- `DesignSection`: flujo y notas de diseño.
- `InstallSection`: pestañas de lenguajes con comandos y ejemplos.
- `ApiSection`: contrato JSON resaltado.

`web/src/utils/urls.ts` exporta `withBase(path)` y `absoluteUrl(path, site)`. `web/src/layouts/BaseLayout.astro` concentra canonical, hreflang, Open Graph, Twitter, JSON-LD, favicon y `theme-color`. El tema se elige en un script inline: `localStorage['bcv-theme']` o `prefers-color-scheme`, y se aplica como `data-theme` en `<html>`. Los botones de copiar usan `navigator.clipboard`.

### SEO y GitHub Pages

La URL pública planeada es `https://cris0d3v.github.io/la-tasita-de-hoy/`. `web/public/sitemap.xml` y `web/public/robots.txt` usan ya esa ruta, y `BaseLayout` genera metadatos absolutos con ese prefijo. `web/astro.config.mjs` define `site: 'https://cris0d3v.github.io'` y `base: '/la-tasita-de-hoy'`, así que `npm run build` genera los assets y enlaces bajo esa ruta sin flags adicionales.

## CI/CD

Hay dos workflows en [`.github/workflows/`](../.github/workflows):

| Workflow | Cuándo | Qué hace |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | Push en cualquier rama y pull requests | Pruebas del core/Python (`unittest`), pruebas del cliente JS (`npm test`) y comprobación + compilación de la web. |
| [`deploy.yml`](../.github/workflows/deploy.yml) | Push a `main` y ejecución manual | Compila la web con la configuración de GitHub Pages, sube `web/dist/` como artefacto y publica con `actions/deploy-pages@v4`. |

Antes del primer despliegue hay que configurar en el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**. El workflow usa Node 24 (Astro 7 requiere >= 22.23.4) e `npm ci` con `web/package-lock.json`.

## Estado de publicación

- Python, JS/TS, C#, Java, Kotlin, PowerShell, Bash, PHP y Laravel tienen guías de instalación en `lib/<lenguaje>/INSTALL.md`; varias apuntan a rutas `path` del repositorio o a repositorios Composer locales, no aún a registros públicos.
- Rust y Go están implementados pero **no verificados localmente** (no hay `cargo`/`go` en el entorno de desarrollo); ver [pruebas](pruebas.md).
- El sitemap es estático, generado a mano; no depende de `@astrojs/sitemap`.
