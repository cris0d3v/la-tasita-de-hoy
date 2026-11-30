# Instalar la extensión Laravel

No hay paquetes publicados en Packagist: se instalan desde rutas locales. La extensión usa el cliente PHP y se registra sola mediante auto-discovery.

En el `composer.json` de tu aplicación añade ambos repositorios de ruta:

```json
{
  "repositories": [
    { "type": "path", "url": "../la-tasita-de-hoy/lib/php" },
    { "type": "path", "url": "../la-tasita-de-hoy/lib/laravel" }
  ]
}
```

Luego instala:

```bash
composer require cris0d3v/la-tasita-de-hoy-laravel:^1.0
```

Laravel registra automáticamente el `ServiceProvider` y el alias `BcvScraper`. Si tu aplicación desactiva el auto-discovery, añade manualmente:

```php
// config/app.php
'providers' => [
    BcvScraper\Laravel\BcvScraperServiceProvider::class,
],
'aliases' => [
    'BcvScraper' => BcvScraper\Laravel\Facades\BcvScraper::class,
],
```

Uso:

```php
use BcvScraper\Laravel\Facades\BcvScraper;

$tasa = BcvScraper::getUsdRate();
$snapshot = BcvScraper::refresh();
```

Para publicar la configuración:

```bash
php artisan vendor:publish --tag=bcv-scraper-config
```

El archivo `config/bcv-scraper.php` acepta `cache_file`, `cache_dir`, `fetch_command`, `python` y `core`. Si no los defines, se usan las variables de entorno `BCV_*` y después los valores por defecto de la librería PHP.

Actualización desde Artisan:

```bash
php artisan bcv:refresh
```

La extensión **no abre HTTP**: `refresh()` delega en `core/bcv_core.py`, que mantiene la regla de una consulta diaria.

Pruebas sin red:

```bash
php lib/laravel/tests/run.php
```

Para desinstalar:

```bash
composer remove cris0d3v/la-tasita-de-hoy-laravel
```
