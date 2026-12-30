Set-Location $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /target:exe /out:OrcusCheck125.exe Protocol.cs WiredGetTransport.cs Check125.cs
if($LASTEXITCODE){throw "build failed"}
.\OrcusCheck125.exe --test
if($LASTEXITCODE){throw "test failed"}
