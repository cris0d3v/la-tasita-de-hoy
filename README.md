<p align="center">
  <img src="images/logo-la-tasita-de-hoy.svg" alt="La Tasita de Hoy" width="720" width="100" height="100"/>
</p>

<h1 align="center">la-tasita-de-hoy</h1>

<p align="center">El tipo de cambio del BCV en un JSON: USD, EUR, CNY, TRY, RUB y fecha valor.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/Licencia-MIT-green?style=for-the-badge" alt="Licencia MIT" /></a>
</p>

> Proyecto independiente y no oficial. No está afiliado ni respaldado por el Banco Central de Venezuela; la fuente oficial sigue siendo el BCV.

## Empezar

Clona el repo y entra en la carpeta:

```bash
git clone https://github.com/cris0d3v/la-tasita-de-hoy.git
cd la-tasita-de-hoy
```

Después elige un lenguaje en los badges de abajo. La versión 1.0.0 está preparada para PyPI y npm; mientras no se publique, las guías instalan desde las rutas locales del clon. Para leer no necesitas instalar nada más: usa un snapshot de ejemplo o el de `~/.bcv-scraper/cache/`. Para actualizar necesitas Python 3.10+ (y Node 20+ si usas JS/TS).

## Lenguajes

Cada badge abre su guía de instalación:

<p align="center">
  <a href="lib/python/INSTALL.md"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white" alt="Python" /></a>
  <a href="lib/js/INSTALL.md"><img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&amp;logo=javascript&amp;logoColor=black" alt="JavaScript" /></a>
  <a href="lib/js/INSTALL.md"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&amp;logo=typescript&amp;logoColor=white" alt="TypeScript" /></a>
  <a href="lib/csharp/INSTALL.md"><img src="https://img.shields.io/badge/C%23-239120?style=for-the-badge&amp;logo=dotnet&amp;logoColor=white" alt="C#" /></a>
  <a href="lib/java/INSTALL.md"><img src="https://img.shields.io/badge/Java-007396?style=for-the-badge&amp;logo=openjdk&amp;logoColor=white" alt="Java" /></a>
  <a href="lib/kotlin/INSTALL.md"><img src="https://img.shields.io/badge/Kotlin-A97BFF?style=for-the-badge&amp;logo=kotlin&amp;logoColor=white" alt="Kotlin" /></a>
  <a href="lib/powershell/INSTALL.md"><img src="https://img.shields.io/badge/PowerShell-5391FE?style=for-the-badge&amp;logo=shell&amp;logoColor=white" alt="PowerShell" /></a>
  <a href="lib/bash/INSTALL.md"><img src="https://img.shields.io/badge/Bash-4EAA25?style=for-the-badge&amp;logo=gnubash&amp;logoColor=white" alt="Bash" /></a>
  <a href="lib/rust/INSTALL.md"><img src="https://img.shields.io/badge/Rust-000000?style=for-the-badge&amp;logo=rust&amp;logoColor=white" alt="Rust" /></a>
  <a href="lib/go/INSTALL.md"><img src="https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&amp;logo=go&amp;logoColor=white" alt="Go" /></a>
  <a href="lib/php/INSTALL.md"><img src="https://img.shields.io/badge/PHP-777BB4?style=for-the-badge&amp;logo=php&amp;logoColor=white" alt="PHP" /></a>
  <a href="lib/laravel/INSTALL.md"><img src="https://img.shields.io/badge/Laravel-FF2D20?style=for-the-badge&amp;logo=laravel&amp;logoColor=white" alt="Laravel" /></a>
</p>

## Cómo funciona

1. `core/bcv_core.py` es el único componente con red: descarga la portada del BCV como máximo **una vez al día** (hora de Caracas).
2. Guarda el snapshot en `~/.bcv-scraper/cache/bcv-YYYY-MM-DD.json`.
3. Los clientes solo leen ese JSON. `refresh()` delega en el descargador; ningún cliente abre HTTP.

`BCV_SCHEDULE_TIMES='["12:00", "16:30"]'` permite trabajar por ventanas horarias en lugar de una sola consulta diaria. No hay `--force` ni reintentos agresivos; más frecuencia corre por tu cuenta y riesgo.

## Uso rápido

Python:

```python
from bcv_scraper import get_usd_rate

print(get_usd_rate())
```

JS / TypeScript:

```js
import { getUsdRate } from "la-tasita-de-hoy";

console.log(getUsdRate());
```

## APIs disponibles

La API es la misma en todos los lenguajes: `getSnapshot()`, `getRate(código)`, `getUsdRate()`, `getValueDate()` y `refresh()`.

- [Python](docs/api/python.md) · [JavaScript](docs/api/javascript.md) · [C#](docs/api/csharp.md)
- [Java](docs/api/java.md) · [Kotlin](docs/api/kotlin.md) · [Go](docs/api/go.md) · [Rust](docs/api/rust.md)
- [PHP](docs/api/php.md) · [Laravel](docs/api/laravel.md) · [PowerShell](docs/api/powershell.md) · [Bash](docs/api/bash.md)
- [Contrato común](docs/api/README.md)

## Datos y caché

- Esquema: [`data/schema.json`](data/schema.json). Ejemplo: [`data/example-snapshot.json`](data/example-snapshot.json).
- Variables principales: `BCV_CACHE_FILE` y `BCV_CACHE_DIR` (dónde leer), `BCV_CORE` y `BCV_FETCH_COMMAND` (cómo actualizar), `BCV_PYTHON` y `BCV_CONTACT`.
- Sin cookies, sin evasión anti-bot, HTTPS con verificación de certificado. Si el BCV responde `403`, `429` o `5xx`, se conserva la caché anterior.

## Más información

- [Web informativa](web/README.md) · [Documentación técnica](docs/README.md)
- [Contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

## Licencia

[MIT](LICENSE). Proyecto independiente: no está afiliado al BCV. Consulta sus términos antes de usar los datos en producción.
