param([string]$Destination)

$target = if ($Destination) {
    $Destination
} else {
    Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'PowerShell/Modules/BcvScraper'
}

New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'BcvScraper.psm1') $target -Force
Copy-Item (Join-Path $PSScriptRoot 'BcvScraper.psd1') $target -Force
Import-Module (Join-Path $target 'BcvScraper.psd1') -Force
Write-Host "Modulo instalado en: $target"
