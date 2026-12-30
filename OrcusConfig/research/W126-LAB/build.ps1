$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    if(!(Test-Path -LiteralPath $csc)){throw 'Required .NET Framework C# compiler unavailable'}
    & $csc /nologo /optimize+ /platform:x64 /target:winexe /main:OrcusFactory126.Program /r:System.Windows.Forms.dll /r:System.Drawing.dll /out:OrcusFactory126.exe FactoryProtocol.cs WiredFactoryTransport.cs FactoryForm.cs FactoryTests.cs
    if($LASTEXITCODE -ne 0){throw 'Compiler failed'}
    $exe=Join-Path $PSScriptRoot 'OrcusFactory126.exe'
    $r=Start-Process -FilePath $exe -ArgumentList '--test','selftest.log' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -Wait
    if($r.ExitCode -ne 0){throw 'Mock self-test failed'}
    Get-Content -LiteralPath 'selftest.log'
    $r=Start-Process -FilePath $exe -ArgumentList '--preview','offline-preview.png' -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -Wait
    if($r.ExitCode -ne 0){throw 'Mock preview failed'}
    Get-FileHash -LiteralPath $exe -Algorithm SHA256
} finally {Pop-Location}
