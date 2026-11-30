# API Laravel

Paquete `cris0d3v/la-tasita-de-hoy-laravel` 1.0.0. Es una capa sobre el cliente PHP: no implementa lectura ni descarga propia, solo inyecta configuración, registra el service provider y expone facade y comando Artisan.

Archivos:

| Archivo | Función |
| --- | --- |
| [`src/BcvScraperServiceProvider.php`](../../lib/laravel/src/BcvScraperServiceProvider.php) | Fusiona la config, mapea opciones a `Client::configure()`, registra singleton `bcv-scraper` y alias de `Client::class`, publica la config y registra el comando. |
| [`config/bcv-scraper.php`](../../lib/laravel/config/bcv-scraper.php) | `cache_file`, `cache_dir`, `fetch_command`, `python`, `core` (todos leen `env()`). |
| [`src/Facades/BcvScraper.php`](../../lib/laravel/src/Facades/BcvScraper.php) | Fachada estática que delega en `BcvScraper\Client`. |
| [`src/Console/RefreshCommand.php`](../../lib/laravel/src/Console/RefreshCommand.php) | Comando `bcv:refresh`, llama a `Client::refresh()` e imprime la fecha valor. |

## Uso

```php
use BcvScraper\Laravel\Facades\BcvScraper;

$snapshot = BcvScraper::getSnapshot();
$usd = BcvScraper::getUsdRate();
$eur = BcvScraper::getRate('eur');
$fecha = BcvScraper::getValueDate();
$actualizado = BcvScraper::refresh();
```

```bash
php artisan bcv:refresh
php artisan vendor:publish --tag=bcv-scraper-config
```

## Firmas de la facade

```php
getSnapshot(?string $file = null): ?array
getRate(string $code, ?string $file = null): ?float
getUsdRate(?string $file = null): ?float
getValueDate(?string $file = null): ?string
refresh(): ?array
```

## Flujo del código

1. El provider ejecuta `mergeConfigFrom(.../config/bcv-scraper.php, 'bcv-scraper')`.
2. `OPTION_MAP` traduce las claves de config a las opciones del cliente: `cache_file -> cacheFile`, `cache_dir -> cacheDir`, `fetch_command -> fetchCommand`, `python -> python`, `core -> core`. Solo se envían valores `string` no vacíos a `Client::configure($options)`.
3. `singleton('bcv-scraper')` y `alias('bcv-scraper', Client::class)` permiten resolver el cliente por contenedor o por tipo.
4. En consola, `publishes()` expone la config y `commands([RefreshCommand::class])` registra `bcv:refresh`.
5. Cada método de la facade llama directamente al método estático equivalente de `Client`; no hay lógica adicional ni HTTP.

## Instalación

```bash
composer require cris0d3v/la-tasita-de-hoy-laravel:^1.0
php artisan vendor:publish --tag=bcv-scraper-config
```

Requiere repositorios Composer `path` para `lib/php` y `lib/laravel`. Compatible con Laravel 10, 11 y 12 (`illuminate/console` e `illuminate/support`).

## Notas

- El `composer.json` declara auto-descubrimiento del provider y el alias `BcvScraper` en `extra.laravel`.
- Si no se publica la config, los valores por defecto vienen de las variables de entorno descritas en [arquitectura](../arquitectura.md#variables-de-entorno).
- `bcv:refresh` respeta la regla de una consulta diaria porque delega en el mismo descargador único.
