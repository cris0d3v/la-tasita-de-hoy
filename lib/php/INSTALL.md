# Instalar el cliente PHP

No hay paquete publicado en Packagist: se instala desde la ruta local del repo.

En el `composer.json` de tu aplicación añade el repositorio de ruta:

```json
{
  "repositories": [
    { "type": "path", "url": "../la-tasita-de-hoy/lib/php" }
  ]
}
```

Luego instala:

```bash
composer require cris0d3v/la-tasita-de-hoy:^1.0
```

Uso:

```php
require 'vendor/autoload.php';

use BcvScraper\Client;

echo Client::getUsdRate();
Client::refresh();
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` (ruta a `core/bcv_core.py`) o `BCV_FETCH_COMMAND`. También puedes pasar esas rutas al arranque:

```php
Client::configure([
    'cacheFile' => '/ruta/a/bcv-2026-11-29.json',
    'core' => '/ruta/a/la-tasita-de-hoy/core/bcv_core.py',
]);
```

Pruebas sin red:

```bash
php lib/php/tests/run.php
```

Para desinstalar:

```bash
composer remove cris0d3v/la-tasita-de-hoy
```
