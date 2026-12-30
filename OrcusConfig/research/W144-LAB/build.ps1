$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /optimize+ /target:exe /out:OrcusCheck144.exe Protocol.cs WiredGetTransport.cs Check144.cs Recovery.cs CueGuard.cs CueSession.cs CueSessionTests.cs
if($LASTEXITCODE -ne 0){throw "build failed"}
.\OrcusCheck144.exe --test
if($LASTEXITCODE -ne 0){throw "test failed"}
