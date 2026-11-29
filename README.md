# la-tasita-de-hoy

Librería y cliente local para leer el **Tipo de Cambio de Referencia** publicado por el Banco Central de Venezuela (USD, EUR, CNY, TRY, RUB + `Fecha Valor`).

> **Proyecto independiente y no oficial:** `la-tasita-de-hoy` no está afiliado, patrocinado, autorizado ni respaldado por el Banco Central de Venezuela (BCV). La fuente oficial de referencia es siempre el propio BCV.

## Regla de oro: control de consultas

Hay **un único componente con acceso a red**: `core/bcv_core.py` (Python 3.10+, solo biblioteca estándar). Por defecto, descarga la portada del BCV como máximo **una vez por día** (fecha de `America/Caracas`) y guarda un snapshot JSON. El resto de lenguajes **solo leen ese JSON**: no realizan peticiones HTTP. Si un cliente quiere actualizar, invoca al descargador, que aplica las mismas reglas.

De forma opcional, puedes configurar `BCV_SCHEDULE_TIMES` con un array JSON de horas en formato 24h (`HH:MM`, en `America/Caracas`), por ejemplo `["12:00", "16:30"]`, para trabajar por ventanas horarias sin repetir intentos dentro de la misma ventana. No existe `--force` ni reintentos agresivos el mismo día.

**Responsabilidad del usuario:** Configurar múltiples horarios diarios con `BCV_SCHEDULE_TIMES` o utilizar los datos en producción corre por cuenta y riesgo del usuario. El proyecto no se hace responsable por bloqueos, limitaciones de acceso, diferencias cambiarias ni consecuencias derivadas de la frecuencia de consultas o del uso de los datos.

### Cumplimiento y seguridad

- `robots.txt` del BCV permite la raíz y pide `Crawl-delay: 10`. Solo se solicita `https://www.bcv.org.ve/`.
- `User-Agent` honesto y verificable, nunca suplantación de navegador ni de persona:
  `la-tasita-de-hoy/1.0 (+https://github.com/cris0d3v/BCV-SCRAPER; contacto: <BCV_CONTACT>)`
- Sin cookies, sin login, sin rotación de IP, sin evasión anti-bot, sin ejecución de JavaScript.
- Timeout de 15 s, límite de 2 MB, HTTPS con verificación de certificado.
- Ante `403`, `429` o `5xx`: se detiene, conserva la caché anterior y reporta el error. Sin reintentos repetidos.
- Lock de archivo atómico y escritura de caché con `tmp` + `rename`.
- Se guardan solo los datos parseados, nunca el HTML crudo.
- **Aviso:** reducir la carga al mínimo no sustituye la autorización del BCV. Revisa sus Términos y Condiciones antes de usar los datos en producción.

## Datos

Esquema: [`data/schema.json`](data/schema.json). Ejemplo: [`data/example-snapshot.json`](data/example-snapshot.json).

```json
{
  "schemaVersion": 1,
  "source": "[https://www.bcv.org.ve/](https://www.bcv.org.ve/)",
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

> La portada del BCV contiene también un bloque «Tipos de Cambio» con fecha 15/05/2019. El parser ignora ese bloque y valida que `valueDate` esté cerca del día de la consulta.

## Dónde vive la caché

Por defecto: `~/.bcv-scraper/cache/bcv-YYYY-MM-DD.json` (el nombre usa el día de la consulta en `America/Caracas`). El estado (`state.json`, con `lastAttemptDay`, ventanas ejecutadas, ETag y último error) y el lock viven en `~/.bcv-scraper/` (se conserva esa ruta por compatibilidad con el diseño base).

Variables de entorno:

| Variable             | Uso                                                                                                                   |
| -------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `BCV_CACHE_FILE`     | Ruta exacta al snapshot (útil al empaquetar la librería).                                                             |
| `BCV_CACHE_DIR`      | Directorio de caché alterno.                                                                                          |
| `BCV_SCHEDULE_TIMES` | Opcional. Array JSON de horas 24h (`["12:00", "16:30"]`) en `America/Caracas`; si se omite, aplica 1 consulta diaria. |
| `BCV_PYTHON`         | Intérprete para `refresh()` (por defecto `python3` en Linux/macOS, `python` en Windows).                              |
| `BCV_CORE`           | Ruta a `core/bcv_core.py` si el cliente no la encuentra caminando hacia arriba.                                       |
| `BCV_FETCH_COMMAND`  | Comando alternativo de actualización, para instalaciones empaquetadas.                                                |
| `BCV_CONTACT`        | Email o URL de contacto incluido en el `User-Agent`.                                                                  |

## Ramas (revisión por lenguaje)

Cada rama parte de la anterior; el diff de cada una contiene solo su propio código.

| Rama                   | Contenido                                                                        |
| ---------------------- | -------------------------------------------------------------------------------- |
| `setup/contrato-datos` | Este README, esquema, fixture de prueba y `.gitignore`.                          |
| `core/python`          | Descargador único + librería Python + tests.                                     |
| `lib/js`               | Cliente Node 20+ (ESM, sin dependencias).                                        |
| `lib/typescript`       | Declaraciones `.d.ts` y comprobación estricta de tipos.                          |
| `lib/csharp`           | Cliente .NET 8 (`System.Text.Json`, sin paquetes).                               |
| `lib/java`             | Cliente Java 17 (sin dependencias externas).                                     |
| `lib/kotlin`           | Cliente Kotlin (sin dependencias externas).                                      |
| `lib/powershell`       | Módulo PowerShell 7 (`ConvertFrom-Json`).                                        |
| `lib/bash-cmd`         | Funciones Bash + `refresh.cmd` para Windows.                                     |
| `lib/rust`             | Cliente Rust con `serde_json` (no verificado: sin `cargo` local).                |
| `lib/go`               | Cliente Go con `encoding/json` (no verificado: sin `go` local).                  |
| `feat/better-comments` | Anotaciones Better Comments y colores en VS Code.                                |
| `feat/installers`      | Comandos nativos de instalación por lenguaje.                                    |
| `feat/webpage`         | Página informativa hecha con Astro (`web/`).                                     |
| `lib/php`              | Cliente PHP 8.1 (sin dependencias, instalación por repositorio `path`).          |
| `lib/laravel`          | Extensión Laravel (provider, facade, config publicable y comando `bcv:refresh`). |

## Página web

Una página estática hecha con Astro que muestra el snapshot (de la caché local o del ejemplo), los comandos de instalación y la API. **No consulta al BCV**.

```bash
cd web
npm install
npm run dev

```

`npm run build` genera `web/dist/`. Ver [`web/README.md`](https://www.google.com/search?q=web/README.md).

## Instalar un lenguaje desde el repositorio

Actualmente las instalaciones parten del código o ruta local del repositorio (sin paquetes públicos aún en todos los registros). La caché es compartida (`~/.bcv-scraper`), así que instalar varios lenguajes **no multiplica** las consultas al BCV por sí solo.

### Comando nativo por lenguaje

Ejecuta **uno** desde la raíz del repo; cada lenguaje usa su gestor habitual:

| Lenguaje   | Comando                                                                                                  | Guía                                                                                     |
| ---------- | -------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Python     | `python -m pip install ./lib/python`                                                                     | [`lib/python/INSTALL.md`](https://www.google.com/search?q=lib/python/INSTALL.md)         |
| JS / TS    | `npm install ./lib/js`                                                                                   | [`lib/js/INSTALL.md`](https://www.google.com/search?q=lib/js/INSTALL.md)                 |
| C#         | `dotnet add MiApp.csproj reference lib/csharp/BcvScraper/BcvScraper.csproj`                              | [`lib/csharp/INSTALL.md`](https://www.google.com/search?q=lib/csharp/INSTALL.md)         |
| Java       | `mvn -f lib/java/pom.xml install`                                                                        | [`lib/java/INSTALL.md`](https://www.google.com/search?q=lib/java/INSTALL.md)             |
| Kotlin     | `mvn -f lib/kotlin/pom.xml install`                                                                      | [`lib/kotlin/INSTALL.md`](https://www.google.com/search?q=lib/kotlin/INSTALL.md)         |
| PowerShell | `pwsh -NoProfile -File lib/powershell/install.ps1`                                                       | [`lib/powershell/INSTALL.md`](https://www.google.com/search?q=lib/powershell/INSTALL.md) |
| Bash / cmd | `bash lib/bash/install.sh`                                                                               | [`lib/bash/INSTALL.md`](https://www.google.com/search?q=lib/bash/INSTALL.md)             |
| Rust       | `cargo add la-tasita-de-hoy --path ./lib/rust`                                                           | [`lib/rust/INSTALL.md`](https://www.google.com/search?q=lib/rust/INSTALL.md)             |
| Go         | `go mod edit -replace=la-tasita-de-hoy=./lib/go && go mod edit -require=la-tasita-de-hoy@v0.0.0`         | [`lib/go/INSTALL.md`](https://www.google.com/search?q=lib/go/INSTALL.md)                 |
| PHP        | `composer require cris0d3v/la-tasita-de-hoy:@dev` (tras configurar el repositorio `path`)                | [`lib/php/INSTALL.md`](https://www.google.com/search?q=lib/php/INSTALL.md)               |
| Laravel    | `composer require cris0d3v/la-tasita-de-hoy-laravel:@dev` (con los repositorios `path` de PHP y Laravel) | [`lib/laravel/INSTALL.md`](https://www.google.com/search?q=lib/laravel/INSTALL.md)       |

Ningún instalador consulta al BCV. Leer nunca abre red; para `refresh()` define `BCV_CORE` si el descargador no está junto al proyecto.

| Lenguaje   | Qué copiar                                                         | Dependencias                       | Para `refresh()`                                                 |
| ---------- | ------------------------------------------------------------------ | ---------------------------------- | ---------------------------------------------------------------- |
| Python     | Paquete pip (`bcv_scraper`), o ambos `.py` juntos si copias a mano | Python 3.10+, stdlib               | `BCV_CORE` o core hermano; leer no lo necesita                   |
| JS / TS    | `lib/js/` completo (`index.js`, `index.d.ts`, `package.json`)      | Node 20+, sin dependencias         | Define `BCV_CORE` o `BCV_FETCH_COMMAND`; leer no requiere Python |
| C#         | `lib/csharp/BcvScraper/` como `ProjectReference`                   | .NET 8, sin paquetes NuGet         | Define `BCV_CORE` si no está junto al repo                       |
| Java       | `lib/java/src/main/java/dev/bcv/scraper/`                          | Java 17, sin dependencias          | Define `BCV_CORE` si no está junto al repo                       |
| Kotlin     | `lib/kotlin/src/main/kotlin/dev/bcv/scraper/`                      | Kotlin + stdlib                    | Define `BCV_CORE` si no está junto al repo                       |
| PowerShell | `lib/powershell/LaTasitaDeHoy.psm1`                                | PowerShell 7                       | Define `BCV_CORE` si no está junto al repo                       |
| Bash / cmd | `lib/bash/bcv-scraper.sh` y, si quieres, `refresh.cmd`             | Bash + Python 3                    | Define `BCV_CORE` si no está junto al repo                       |
| Rust       | `lib/rust/` como dependencia `path`                                | `serde` / `serde_json` (crates.io) | Define `BCV_CORE` si no está junto al repo                       |
| Go         | `lib/go/` con un `replace` en tu `go.mod`                          | Go 1.21, sin dependencias externas | Define `BCV_CORE` si no está junto al repo                       |
| PHP        | `lib/php/` con autoload PSR-4 `BcvScraper\`                        | PHP 8.1+, sin dependencias         | Define `BCV_CORE` si no está junto al repo                       |
| Laravel    | `lib/laravel/` con provider, facade y config                       | Laravel 10-12 sobre el cliente PHP | Usa `php artisan bcv:refresh`; sigue las reglas de consulta      |

### Ejemplo: solo Python

```text
mi-app/
  bcv/
    __init__.py
    bcv_core.py      <- copia de core/
    bcv_scraper.py   <- copia de lib/python/

```

`bcv/__init__.py`:

```python
from .bcv_scraper import get_rate, get_snapshot, get_usd_rate, get_value_date, refresh

```

```python
from bcv import get_usd_rate

print(get_usd_rate())

```

Ese ejemplo de copia manual necesita ambos archivos juntos. Con `pip install ./lib/python` no hace falta copiar el core para **leer**: `refresh()` lo busca en `BCV_CORE`, junto al módulo o en un `core/bcv_core.py` por encima del proyecto.

### Ejemplo: solo JS / TypeScript

Copia `lib/js/` a `mi-app/bcv-js/` y usa:

```js
import { getUsdRate, getSnapshot } from "./bcv-js/index.js";
```

Para **leer** no necesitas Python. Para **actualizar**, define `BCV_CORE` apuntando a `core/bcv_core.py` (o `BCV_FETCH_COMMAND`), porque el descargador vive fuera de la carpeta del cliente.

### Regla que no cambia al instalar por separado

Los clientes solo leen la caché; ninguno abre HTTP. Si solo quieres consumir datos, basta el cliente y un snapshot accesible (por defecto `~/.bcv-scraper/cache/`, o `BCV_CACHE_FILE`). Si quieres poder actualizar, lleva también el descargador único y configura `BCV_CORE`. Así se evita que las librerías cliente multipliquen las peticiones HTTP.

## API (uniforme en todos los lenguajes)

- `getSnapshot()` → snapshot del día, o `null` si no hay caché.
- `getRate(código)` → `number` o `null`.
- `getUsdRate()` → atajo para `getRate("USD")`.
- `getValueDate()` → `YYYY-MM-DD` o `null`.
- `refresh()` → invoca al descargador; nunca abre una conexión desde el cliente.

## Pruebas

Cada rama incluye sus pruebas. La fixture mínima local `tests/fixtures/bcv_home_2026-11-30.html` contiene el fragmento HTML de prueba necesario (incluido el caso del bloque obsoleto de 2019) para verificar el parser sin consultar al BCV ni copiar el portal completo.

## Documentación técnica

Arquitectura, contrato de datos y el código que sigue cada API en [`docs/`](docs/README.md).

## Contribuir y seguridad

- [CONTRIBUTING.md](CONTRIBUTING.md): cómo preparar el entorno, probar los cambios y abrir un pull request.
- [SECURITY.md](SECURITY.md): alcance, canal privado para reportar vulnerabilidades y reglas que todo cambio debe preservar.
