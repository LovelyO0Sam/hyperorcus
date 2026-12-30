param([string]$Source='D:\SuperLamzu',[string]$Stock='D:\Orcus')
$ErrorActionPreference='Stop'
function Invoke-Checked($Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
Push-Location $PSScriptRoot
try {
    $fw = Join-Path $Source '.venv\Scripts\python.exe'
    Invoke-Checked $fw @('stage.py',$Source)
    New-Item -ItemType Directory -Force bin\stock,release\beta10 | Out-Null
    Copy-Item "$Stock\LAMZU*.exe" bin\stock
    Push-Location bin\source
    try {
        Invoke-Checked $fw @('-m','ORCUS','patch')
        Invoke-Checked $fw @('-m','ORCUS','package','--source-dir','..\stock','--output-dir','..\..\release\beta10')
    } finally { Pop-Location }
    & .\package-gui.ps1 -Source $Source
} finally { Pop-Location }
