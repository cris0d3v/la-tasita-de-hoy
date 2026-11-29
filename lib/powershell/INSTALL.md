# Instalar y publicar el módulo PowerShell

El módulo `LaTasitaDeHoy` es independiente: el manifiesto y el `.psm1` viven solo en `lib/powershell/`. Las funciones siguen llamándose `Get-Bcv*`, para no romper el código existente.

## Desde el repositorio local

```powershell
pwsh -NoProfile -File ../BCV-SCRAPER/lib/powershell/install.ps1
```

O elige otra ruta:

```powershell
pwsh -NoProfile -File ../BCV-SCRAPER/lib/powershell/install.ps1 -Destination "$HOME/MisModulos/LaTasitaDeHoy"
```

Uso:

```powershell
Import-Module LaTasitaDeHoy
Get-BcvUsdRate
Update-BcvSnapshot
```

Si instalaste en una ruta personalizada que no está en `$env:PSModulePath`, importa el manifiesto directamente: `Import-Module "$HOME/MisModulos/LaTasitaDeHoy/LaTasitaDeHoy.psd1"`.

Para desinstalar: elimina la carpeta `LaTasitaDeHoy` de tu ruta de módulos. Define `BCV_CORE` si el repo no está junto al módulo y quieres `Update-BcvSnapshot`.

## Verificar el manifiesto y las funciones

Desde la raíz del repo:

```powershell
pwsh -NoProfile -Command "Test-ModuleManifest ./lib/powershell/LaTasitaDeHoy.psd1 | Format-List Name,Version,Author,Description"
pwsh -NoProfile -File ./lib/powershell/tests/LaTasitaDeHoy.Tests.ps1
```

## Probar una publicación local

Se crea un repositorio de archivos para no depender de PowerShell Gallery:

```powershell
$feed = Join-Path (Get-Location) 'psgallery'
New-Item -ItemType Directory -Force $feed | Out-Null
Register-PSRepository -Name LocalTest -SourceLocation $feed -PublishLocation $feed -InstallationPolicy Trusted
Publish-Module -Path ./lib/powershell -Repository LocalTest
Install-Module LaTasitaDeHoy -Repository LocalTest -Scope CurrentUser -Force
Import-Module LaTasitaDeHoy -Force
Get-BcvUsdRate
```

## Publicar en PowerShell Gallery

```powershell
Install-Module PowerShellGet -Scope CurrentUser -Force
$env:PSGALLERY_API_KEY = 'tu-api-key'
Publish-Module -Path ./lib/powershell -Repository PSGallery -NuGetApiKey $env:PSGALLERY_API_KEY
```

Antes hay que iniciar sesión con la cuenta propietaria del nombre `LaTasitaDeHoy` en https://www.powershellgallery.com/. La licencia declarada en el manifiesto apunta a `LICENSE` (MIT).
