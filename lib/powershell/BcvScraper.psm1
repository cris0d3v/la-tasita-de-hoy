# ! El modulo solo lee la cache; Update-BcvSnapshot delega en el descargador.

$script:Codes = @('USD', 'EUR', 'CNY', 'TRY', 'RUB')

function Get-BcvCachePath {
    param([string] $CacheFile)

    if ($CacheFile) { return [IO.Path]::GetFullPath($CacheFile) }
    if ($env:BCV_CACHE_FILE) { return [IO.Path]::GetFullPath($env:BCV_CACHE_FILE) }

    $dir = if ($env:BCV_CACHE_DIR) {
        [IO.Path]::GetFullPath($env:BCV_CACHE_DIR)
    } else {
        Join-Path $HOME '.bcv-scraper/cache'
    }
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { return $null }

    Get-ChildItem -LiteralPath $dir -Filter 'bcv-*.json' -File |
        Sort-Object Name -Descending |
        Select-Object -First 1 -ExpandProperty FullName
}

function Get-BcvSnapshot {
    param([string] $CacheFile)

    $path = Get-BcvCachePath $CacheFile
    if (-not $path -or -not (Test-Path -LiteralPath $path -PathType Leaf)) { return $null }

    $snapshot = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($snapshot.schemaVersion -ne 1 -or $snapshot.source -ne 'https://www.bcv.org.ve/') {
        throw 'snapshot invalido'
    }
    foreach ($code in $script:Codes) {
        $value = $snapshot.rates.$code
        if ($null -eq $value -or $value -le 0) { throw "tasa invalida: $code" }
    }
    return $snapshot
}

function Get-BcvRate {
    param(
        [string] $Currency = 'USD',
        [string] $CacheFile
    )

    $snapshot = Get-BcvSnapshot $CacheFile
    if ($null -eq $snapshot) { return $null }
    return $snapshot.rates.($Currency.ToUpperInvariant())
}

function Get-BcvUsdRate {
    param([string] $CacheFile)
    return Get-BcvRate -Currency USD -CacheFile $CacheFile
}

function Get-BcvValueDate {
    param([string] $CacheFile)
    $snapshot = Get-BcvSnapshot $CacheFile
    if ($snapshot) { return $snapshot.valueDate }
    return $null
}

# ? BCV_CORE permite usar el modulo sin clonar el repo.
function Find-BcvCore {
    $dir = $PSScriptRoot
    for ($i = 0; $i -lt 6; $i++) {
        $candidate = Join-Path $dir 'core/bcv_core.py'
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
        $dir = Split-Path -Parent $dir
    }
    throw 'no se encontro core/bcv_core.py; define BCV_CORE'
}

function Update-BcvSnapshot {
    param([string] $CacheFile)

    if ($env:BCV_FETCH_COMMAND) {
        & $env:BCV_FETCH_COMMAND | Out-Null
    } else {
        $python = if ($env:BCV_PYTHON) {
            $env:BCV_PYTHON
        } elseif ($IsWindows -or $env:OS -eq 'Windows_NT') {
            'python'
        } else {
            'python3'
        }
        $core = if ($env:BCV_CORE) { $env:BCV_CORE } else { Find-BcvCore }
        & $python $core refresh | Out-Null
    }
    if ($LASTEXITCODE -ne 0) { throw "fallo el descargador (exit $LASTEXITCODE)" }

    return Get-BcvSnapshot $CacheFile
}

Export-ModuleMember -Function Get-BcvSnapshot, Get-BcvRate, Get-BcvUsdRate, Get-BcvValueDate, Update-BcvSnapshot
