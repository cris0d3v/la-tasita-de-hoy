param([string]$Destination)

$target = if ($Destination) {
    $Destination
} else {
    Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'PowerShell/Modules/LaTasitaDeHoy'
}

New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'LaTasitaDeHoy.psm1') $target -Force
Copy-Item (Join-Path $PSScriptRoot 'LaTasitaDeHoy.psd1') $target -Force
Import-Module (Join-Path $target 'LaTasitaDeHoy.psd1') -Force
Write-Host "Modulo instalado en: $target"
