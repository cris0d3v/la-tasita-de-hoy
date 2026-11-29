$ErrorActionPreference = 'Stop'

Import-Module (Join-Path $PSScriptRoot '../LaTasitaDeHoy.psm1') -Force

$fixture = (Resolve-Path (Join-Path $PSScriptRoot '../../../data/example-snapshot.json')).Path

$snapshot = Get-BcvSnapshot -CacheFile $fixture
if ($snapshot.valueDate -ne '2026-11-30') { throw 'valueDate incorrecto' }
if ((Get-BcvRate -Currency usd -CacheFile $fixture) -ne 928.5454) { throw 'USD incorrecto' }
if ((Get-BcvUsdRate -CacheFile $fixture) -ne 928.5454) { throw 'Get-BcvUsdRate incorrecto' }
if ((Get-BcvValueDate -CacheFile $fixture) -ne '2026-11-30') { throw 'Get-BcvValueDate incorrecto' }
if ($null -ne (Get-BcvRate -Currency XXX -CacheFile $fixture)) { throw 'divisa desconocida debe ser null' }

'PowerShell OK'
