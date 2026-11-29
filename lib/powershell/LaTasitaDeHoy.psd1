@{
    RootModule = 'LaTasitaDeHoy.psm1'
    ModuleVersion = '1.0.0'
    GUID = 'b1f4d5b2-2f9d-4f2f-8b1e-6bb9c9f2d001'
    Author = 'Cristian Martínez'
    CompanyName = 'la-tasita-de-hoy'
    Copyright = '(c) 2026 Cristian Martínez. Todos los derechos reservados.'
    Description = 'Modulo de solo lectura del snapshot del BCV (la-tasita-de-hoy)'
    PowerShellVersion = '7.0'
    FunctionsToExport = @(
        'Get-BcvSnapshot',
        'Get-BcvRate',
        'Get-BcvUsdRate',
        'Get-BcvValueDate',
        'Update-BcvSnapshot'
    )
    CmdletsToExport = @()
    VariablesToExport = @()
    AliasesToExport = @()
    PrivateData = @{
        PSData = @{
            Tags = @('bcv', 'venezuela', 'tipo-de-cambio', 'snapshot')
            ProjectUri = 'https://github.com/cris0d3v/BCV-SCRAPER'
            LicenseUri = 'https://github.com/cris0d3v/BCV-SCRAPER/blob/main/LICENSE'
        }
    }
}
