# Instalar el módulo PowerShell

No hay módulo publicado en PowerShell Gallery: el instalador copia el módulo a la carpeta de módulos del usuario.

```powershell
pwsh -NoProfile -File ../BCV-SCRAPER/lib/powershell/install.ps1
```

O elige otra ruta:

```powershell
pwsh -NoProfile -File ../BCV-SCRAPER/lib/powershell/install.ps1 -Destination "$HOME/MisModulos/BcvScraper"
```

Uso:

```powershell
Import-Module BcvScraper
Get-BcvUsdRate
Update-BcvSnapshot
```

Si instalaste en una ruta personalizada que no está en `$env:PSModulePath`, importa el manifiesto directamente: `Import-Module "$HOME/MisModulos/BcvScraper/BcvScraper.psd1"`.

Para desinstalar: elimina la carpeta `BcvScraper` de tu ruta de módulos. Define `BCV_CORE` si el repo no está junto al módulo y quieres `Update-BcvSnapshot`.
