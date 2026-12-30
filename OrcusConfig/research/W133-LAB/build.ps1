Set-Location $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /target:exe /out:OrcusCheck133.exe Protocol.cs WiredGetTransport.cs Check133.cs Recovery.cs
if($LASTEXITCODE){throw "build failed"}
.\OrcusCheck133.exe --test
if($LASTEXITCODE){throw "test failed"}
