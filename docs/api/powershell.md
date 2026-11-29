# API PowerShell

Archivos: [`LaTasitaDeHoy.psm1`](../../lib/powershell/LaTasitaDeHoy.psm1) y [`LaTasitaDeHoy.psd1`](../../lib/powershell/LaTasitaDeHoy.psd1). Módulo `LaTasitaDeHoy` 1.0.0, PowerShell >= 7, sin dependencias (`ConvertFrom-Json`).

```powershell
Import-Module LaTasitaDeHoy

$snapshot = Get-BcvSnapshot
$usd = Get-BcvUsdRate
$eur = Get-BcvRate -Currency eur
$fecha = Get-BcvValueDate
$actualizado = Update-BcvSnapshot
```

## Funciones exportadas

```powershell
Get-BcvSnapshot   [-CacheFile <string>]
Get-BcvRate       [-Currency <string>] [-CacheFile <string>]   # Currency por defecto: USD
Get-BcvUsdRate    [-CacheFile <string>]
Get-BcvValueDate  [-CacheFile <string>]
Update-BcvSnapshot [-CacheFile <string>]
```

## Flujo del código

- `Get-BcvCachePath` respeta `-CacheFile`, `$env:BCV_CACHE_FILE`, `$env:BCV_CACHE_DIR` o `$HOME/.bcv-scraper/cache`; filtra `bcv-*.json`, ordena por nombre descendente y toma el primero.
- `Get-BcvSnapshot` lee con `Get-Content -Raw -Encoding UTF8 | ConvertFrom-Json` y valida `schemaVersion -ne 1`, `source` y las cinco tasas > 0; lanza `throw` si algo falla.
- `Get-BcvRate` convierte el código con `ToUpperInvariant()` y devuelve `$snapshot.rates.($Currency.ToUpperInvariant())`.
- `Find-BcvCore` sube 6 niveles desde `$PSScriptRoot`, salvo que exista `$env:BCV_CORE`.
- `Update-BcvSnapshot`: si hay `$env:BCV_FETCH_COMMAND`, lo invoca con `&`; si no, usa `$env:BCV_PYTHON` o `python`/`python3` según plataforma y ejecuta `& $python $core refresh`. Comprueba `$LASTEXITCODE` y devuelve `Get-BcvSnapshot -CacheFile ...`.

## Instalación

```powershell
pwsh -NoProfile -File lib/powershell/install.ps1
```

El instalador copia el módulo a la carpeta de módulos del usuario; admite `-Destination` para otra ruta.

## Notas

- Es la única API que usa nombres verbales (`Get-*`, `Update-*`) en lugar de `get*`/`refresh`.
- `-Currency XXX` devuelve `$null` sin lanzar.
- El manifiesto declara `PowerShellVersion = '7.0'` y las cinco funciones en `FunctionsToExport`.
