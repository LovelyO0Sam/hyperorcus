$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    if(!(Test-Path -LiteralPath $csc)){throw 'Required .NET Framework C# compiler unavailable'}
    & $csc /nologo /optimize+ /platform:x64 /target:winexe /main:OrcusFactory140.Program /win32manifest:app.manifest /r:System.Windows.Forms.dll /r:System.Drawing.dll /out:OrcusFactory140.exe OperationGate.cs FactoryProtocol.cs WiredFactoryTransport.cs FactoryForm.cs FactoryTests.cs W140Tests.cs
    if($LASTEXITCODE -ne 0){throw 'Compiler failed'}
    & $csc /nologo /optimize+ /platform:x64 /target:exe /main:OrcusFactory140.ReadOnly /out:ReadOnly.exe OperationGate.cs FactoryProtocol.cs WiredFactoryTransport.cs ReadOnly.cs
    if($LASTEXITCODE -ne 0){throw 'ReadOnly compiler failed'}
    $exe=Join-Path $PSScriptRoot 'OrcusFactory140.exe'
    $r=Start-Process -FilePath $exe -ArgumentList '--test','selftest.log' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -Wait
    if($r.ExitCode -ne 0){throw 'Mock self-test failed'}
    Get-Content -LiteralPath 'selftest.log'
    $r=Start-Process -FilePath $exe -ArgumentList '--preview','offline-preview.png' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -Wait
    if($r.ExitCode -ne 0){throw 'Mock preview failed'}
    Get-FileHash -LiteralPath $exe -Algorithm SHA256
} finally {Pop-Location}
