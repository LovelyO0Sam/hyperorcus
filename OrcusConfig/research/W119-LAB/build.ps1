# Host-only reproducible build. No device access or updater execution.
param([string]$OutputPath = (Join-Path $PSScriptRoot 'OrcusMonitor119-rebuilt.exe'))
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) { throw 'Requires installed .NET Framework C# compiler.' }
$names = @('Protocol.cs','WiredGetTransport.cs','FunctionalCheck.cs','MonitorForm.cs','SelfTests.cs')
$sources = $names | ForEach-Object { Join-Path $PSScriptRoot $_ }
& $compiler /nologo /optimize+ /target:winexe /reference:System.Windows.Forms.dll /reference:System.Drawing.dll "/out:$OutputPath" @sources
if ($LASTEXITCODE -ne 0) { throw 'Compilation failed.' }
Write-Output "Built host-only application: $OutputPath"
