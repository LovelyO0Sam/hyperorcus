[CmdletBinding()]
param(
    [switch]$Replace,
    [switch]$Help
)

$ErrorActionPreference = 'Stop'

if ($Help) {
    Write-Host 'Usage: .\Build-W215-R42-Updater.ps1 [-Replace]'
    Write-Host '  -Replace  rebuild an existing W215-R42-1.10-CUSTOM-UPDATER directory'
    exit 0
}

# Works from both research\W215-LAB and release\W215-R42-1.10-CUSTOM-UPDATER.
$orcus = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$builder = Join-Path $orcus 'research\W215-LAB\build_updater_1.10.py'
if (-not (Test-Path -LiteralPath $builder)) {
    Write-Error "Build script not found: $builder"
    exit 1
}

$builderArgs = @('-B', $builder)
if ($Replace) {
    $builderArgs += '--replace'
}

& python @builderArgs
exit $LASTEXITCODE
