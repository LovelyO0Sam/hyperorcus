[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$BuilderArgs
)

$ErrorActionPreference = 'Stop'
$builder = Join-Path $PSScriptRoot 'build_orcus_updater.py'
& python -B $builder @BuilderArgs
exit $LASTEXITCODE
