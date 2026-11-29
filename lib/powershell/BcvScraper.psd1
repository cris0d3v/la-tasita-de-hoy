@{
    RootModule = 'BcvScraper.psm1'
    ModuleVersion = '1.0.0'
    GUID = 'b1f4d5b2-2f9d-4f2f-8b1e-6bb9c9f2d001'
    Author = 'Cristian Martínez'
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
}
