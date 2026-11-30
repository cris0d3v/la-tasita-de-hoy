# Instalar y publicar el módulo PowerShell

El módulo `LaTasitaDeHoy` es independiente: el manifiesto y el `.psm1` viven solo en `lib/powershell/`. Las funciones siguen llamándose `Get-Bcv*`, para no romper el código existente.

## Desde el repositorio local

```powershell
pwsh -NoProfile -File ../la-tasita-de-hoy/lib/powershell/install.ps1
```

O elige otra ruta:

```powershell
pwsh -NoProfile -File ../la-tasita-de-hoy/lib/powershell/install.ps1 -Destination "$HOME/MisModulos/LaTasitaDeHoy"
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

## Verificación local sin publicar

`Publish-Module` exige que la carpeta que publicas se llame igual que el módulo. Prepara un escenario con ese nombre y comprueba la importación:

```powershell
$stage = Join-Path (Get-Location) 'demo-ps/LaTasitaDeHoy'
New-Item -ItemType Directory -Force $stage | Out-Null
Copy-Item ./lib/powershell/LaTasitaDeHoy.psm1, ./lib/powershell/LaTasitaDeHoy.psd1 -Destination $stage -Force
pwsh -NoProfile -Command "Import-Module '$stage/LaTasitaDeHoy.psd1'; Get-BcvUsdRate"
```

En este equipo `Publish-Module` contra un repositorio de archivos no se pudo verificar: PowerShellGet 2.2.6 informa `Source parameter was not specified` al usar el proveedor NuGet local. `Test-ModuleManifest` y las pruebas del módulo sí pasan.

## Publicar en PowerShell Gallery

```powershell
Install-Module PowerShellGet -Scope CurrentUser -Force
$stage = Join-Path (Get-Location) 'demo-ps/LaTasitaDeHoy'
New-Item -ItemType Directory -Force $stage | Out-Null
Copy-Item ./lib/powershell/LaTasitaDeHoy.psm1, ./lib/powershell/LaTasitaDeHoy.psd1 -Destination $stage -Force
$env:PSGALLERY_API_KEY = 'tu-api-key'
Publish-Module -Path $stage -Repository PSGallery -NuGetApiKey $env:PSGALLERY_API_KEY
```

La cuenta debe ser propietaria del nombre `LaTasitaDeHoy` en https://www.powershellgallery.com/.

Antes hay que iniciar sesión con la cuenta propietaria del nombre `LaTasitaDeHoy` en https://www.powershellgallery.com/. La licencia declarada en el manifiesto apunta a `LICENSE` (MIT).
