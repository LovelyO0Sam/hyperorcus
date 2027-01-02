$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    if(!(Test-Path -LiteralPath $csc)){throw 'Required .NET Framework C# compiler unavailable'}
    & $csc /nologo /optimize+ /platform:x64 /target:winexe /main:OrcusFactory140.Program /win32manifest:app.manifest /r:System.Windows.Forms.dll /r:System.Drawing.dll /out:OrcusFactoryBattery.exe OperationGate.cs FactoryProtocol.cs WiredFactoryTransport.cs FactoryForm.cs FactoryTests.cs W140Tests.cs BatteryTests.cs
    if($LASTEXITCODE -ne 0){throw 'Compiler failed'}
    $exe=Join-Path $PSScriptRoot 'OrcusFactoryBattery.exe'
    # --test exclusively creates local mock wires/forms; no real device transport.
    $r=Start-Process -FilePath $exe -ArgumentList '--test','selftest.log' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -Wait
    if($r.ExitCode -ne 0){if(Test-Path -LiteralPath 'selftest.log.error'){Get-Content -LiteralPath 'selftest.log.error'};throw 'Mock self-test failed'}
    Get-Content -LiteralPath 'selftest.log'
    Get-FileHash -LiteralPath $exe -Algorithm SHA256
} finally {Pop-Location}

