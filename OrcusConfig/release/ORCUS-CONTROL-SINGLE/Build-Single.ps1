$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$source=Join-Path $root 'source'
$exe=Join-Path $root 'OrcusControl.exe'
$csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if(!(Test-Path -LiteralPath $csc)){throw 'Required .NET Framework C# compiler unavailable. Install the supported runtime/developer tools separately.'}
if(Test-Path -LiteralPath ($exe+'.config')){throw 'Unexpected sidecar: single-file build requires no exe.config'}
Push-Location -LiteralPath $source
try{
    & $csc /nologo /optimize+ /platform:x64 /target:winexe /main:OrcusFactory140.Program /win32manifest:app.manifest /r:System.Windows.Forms.dll /r:System.Drawing.dll "/out:$exe" /resource:W112-mock.bin,W112-mock.bin /resource:W118-mock.bin,W118-mock.bin /resource:W127-mock.bin,W127-mock.bin /resource:W131-mock.bin,W131-mock.bin /resource:W134-mock.bin,W134-mock.bin OperationGate.cs FactoryProtocol.cs WiredFactoryTransport.cs FactoryForm.cs FactoryTests.cs W140Tests.cs BatteryTests.cs SingleTests.cs
    if($LASTEXITCODE -ne 0){throw 'Compiler failed'}
}finally{Pop-Location}
# Run test-mode only in a fresh private subdirectory containing exactly the EXE.
# Save output outside this subdirectory and verify that no extra companion appeared.
$proof=Join-Path $root ('.single-file-test-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $proof | Out-Null
$resolved=(Resolve-Path -LiteralPath $proof).Path
$expectedRoot=(Resolve-Path -LiteralPath $root).Path
if(!(($resolved+'\').StartsWith($expectedRoot+'\',[StringComparison]::OrdinalIgnoreCase)) -or (Split-Path -Parent $resolved) -ine $expectedRoot){throw 'Unexpected proof folder location'}
$isolated=Join-Path $proof 'OrcusControl.exe'
Copy-Item -LiteralPath $exe -Destination $isolated
try{
    $before=@(Get-ChildItem -LiteralPath $proof -Force)
    if($before.Count -ne 1 -or $before[0].Name -ne 'OrcusControl.exe'){throw 'Not an isolated one-file test'}
    $self=Join-Path $root 'selftest.log'
    $start=Join-Path $root 'startup-test.log'
    $preview=Join-Path $root 'offline-preview.png'
    foreach($case in @(@('--test',$self),@('--startup-test',$start),@('--preview',$preview))){
        $output=$case[1]
        $args=@($case[0],('"'+$output+'"'))
        $r=Start-Process -FilePath $isolated -ArgumentList $args -WorkingDirectory $proof -WindowStyle Hidden -PassThru -Wait
        if($r.ExitCode -ne 0){
            if(Test-Path -LiteralPath ($output+'.error')){Get-Content -LiteralPath ($output+'.error')}
            throw ('Isolated mock '+$case[0]+' failed')
        }
        if(!(Test-Path -LiteralPath $output)){throw ('Missing mock output '+$case[0])}
    }
    $after=@(Get-ChildItem -LiteralPath $proof -Force)
    if($after.Count -ne 1 -or $after[0].Name -ne 'OrcusControl.exe'){throw 'Unexpected companion created'}
    $same=(Get-FileHash -LiteralPath $isolated).Hash -ceq (Get-FileHash -LiteralPath $exe).Hash
    if(!$same){throw 'Isolated EXE hash mismatch'}
    "PASS: isolated directory only OrcusControl.exe before/after --test, --startup-test and --preview; identical binary; no config or mock sidecars. No real HID access." | Set-Content -Encoding UTF8 -LiteralPath (Join-Path $root 'single-file-proof.log')
    Get-Content -LiteralPath $self
    Get-Content -LiteralPath $start
    Get-FileHash -LiteralPath $exe -Algorithm SHA256
}finally{
    # Literal, nonrecursive cleanup of only the isolated proof executable and empty folder.
    if(Test-Path -LiteralPath $isolated){Remove-Item -LiteralPath $isolated}
    if((Test-Path -LiteralPath $proof) -and -not @(Get-ChildItem -LiteralPath $proof -Force).Count){Remove-Item -LiteralPath $proof}
}
