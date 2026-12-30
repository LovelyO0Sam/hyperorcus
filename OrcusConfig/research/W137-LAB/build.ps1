Set-Location $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /target:exe /out:OrcusCheck137.exe Protocol.cs WiredGetTransport.cs Check137.cs Recovery.cs CueGuard.cs
if($LASTEXITCODE){throw "build failed"}
.\OrcusCheck137.exe --test
if($LASTEXITCODE){throw "test failed"}
