# API PHP

Archivo: [`lib/php/src/Client.php`](../../lib/php/src/Client.php). Paquete `cris0d3v/la-tasita-de-hoy` 1.0.0, PHP >= 8.1, sin dependencias, autoload PSR-4 `BcvScraper\`.

```php
use BcvScraper\Client;

$snapshot = Client::getSnapshot();     // ?array
$usd = Client::getUsdRate();           // ?float
$eur = Client::getRate('eur');         // ?float
$fecha = Client::getValueDate();       // ?string
$actualizado = Client::refresh();      // ?array

Client::configure(['cacheFile' => '/ruta/snapshot.json']);
```

## Firmas exactas

```php
public static function configure(array $options): void
public static function cachePath(): ?string
public static function getSnapshot(?string $file = null): ?array
public static function getRate(string $code, ?string $file = null): ?float
public static function getUsdRate(?string $file = null): ?float
public static function getValueDate(?string $file = null): ?string
public static function refresh(): ?array
```

Opciones aceptadas por `configure()`: `cacheFile`, `cacheDir`, `fetchCommand`, `python`, `core`. Cada opción tiene prioridad sobre la variable de entorno equivalente.

## Flujo del código

- `option($key, $env, $default)` lee primero `self::$options` y luego `getenv()`.
- `expand(string $path)` normaliza barras, resuelve `~/` con `HOME` o `USERPROFILE` y convierte rutas relativas en absolutas con `getcwd()`.
- `cachePath()` usa `cacheFile`/`BCV_CACHE_FILE`, sino `cacheDir`/`BCV_CACHE_DIR` o `~/.bcv-scraper/cache`, filtra `bcv-\d{4}-\d{2}-\d{2}\.json` con `preg_match`, ordena con `rsort()` y toma el primero.
- `getSnapshot()` lee con `file_get_contents`, decodifica con `json_decode(..., JSON_THROW_ON_ERROR)` y valida con `check()`. Errores -> `RuntimeException`.
- `check()` exige `schemaVersion === 1`, la URL exacta y las cinco tasas numéricas > 0. Devuelve el array completo.
- `corePath()` respeta `core`/`BCV_CORE` y si no sube 6 niveles desde `__DIR__` buscando `core/bcv_core.py`.
- `refresh()` usa `fetchCommand`/`BCV_FETCH_COMMAND` con `exec()`, o `<python> <core> refresh` con `escapeshellarg()`. Si el status != 0 lanza `RuntimeException` con la salida; si todo va bien devuelve `getSnapshot()`.

## Instalación

```bash
composer require cris0d3v/la-tasita-de-hoy:^1.0
```

Requiere configurar un repositorio Composer de tipo `path` apuntando a `lib/php` (ver [`INSTALL.md`](../../lib/php/INSTALL.md)).

## Notas

- Es la única API que permite inyectar todas las opciones desde código, sin depender de variables de entorno.
- `refresh()` no acepta parámetro de archivo: usa la configuración actual.
- `getRate` aplica `strtoupper()` y devuelve `null` para códigos desconocidos.
