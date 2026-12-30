Set-Location $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /target:exe /out:OrcusCheck129.exe Protocol.cs WiredGetTransport.cs Check129.cs Recovery.cs
if($LASTEXITCODE){throw "build failed"}
.\OrcusCheck129.exe --test
if($LASTEXITCODE){throw "test failed"}
