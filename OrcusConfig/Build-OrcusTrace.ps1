# Build local read-only diagnostics from the existing ORCUS sources.
$ErrorActionPreference='Stop'
$csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
Push-Location $PSScriptRoot
try {
    if(-not (Test-Path measurements)){New-Item -Type Directory measurements | Out-Null}
    & $csc /nologo /platform:x64 /out:measurements\PhaseHostTrace.exe PhaseHostTrace.cs
    if($LASTEXITCODE -ne 0){throw 'Raw Input build failed'}
    & $csc /nologo /platform:x64 /out:measurements\PhaseRateCheck.exe PhaseRateCheck.cs control-studio-v3\NativeProtocol.cs control-studio-v3\OrcusTransport.cs Advanced.cs Timings.cs WiredProtocol.cs
    if($LASTEXITCODE -ne 0){throw 'Read-only rate check build failed'}
    .\measurements\PhaseHostTrace.exe --self-test
    if($LASTEXITCODE -ne 0){throw 'Parser/notification tests failed'}
} finally {
    Pop-Location
}
