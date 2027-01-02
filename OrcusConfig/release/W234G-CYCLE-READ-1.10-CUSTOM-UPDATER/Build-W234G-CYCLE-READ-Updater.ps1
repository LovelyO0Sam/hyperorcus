[CmdletBinding()]
param(
    [switch]$Replace,
    [switch]$Help
)

$ErrorActionPreference = 'Stop'

if ($Help) {
    Write-Host 'Usage: .\Build-W234G-CYCLE-READ-Updater.ps1 [-Replace]'
    Write-Host '  -Replace  rebuild this updater directory from build-config.json'
    exit 0
}

$builder = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) 'updater-builder\build_orcus_updater.py'
if (-not (Test-Path -LiteralPath $builder)) {
    $builder = 'D:/code/ViperV4Pro-OpenConfig/OrcusConfig/updater-builder/build_orcus_updater.py'
}
$config = Join-Path $PSScriptRoot 'build-config.json'
if (-not (Test-Path -LiteralPath $builder)) {
    Write-Error "Builder not found: $builder"
    exit 1
}
if (-not (Test-Path -LiteralPath $config)) {
    Write-Error "Build configuration not found: $config"
    exit 1
}

$builderArgs = @('-B', $builder, '--config', $config, '--output', $PSScriptRoot)
if ($Replace) {
    $builderArgs += '--replace'
}

& python @builderArgs
exit $LASTEXITCODE
