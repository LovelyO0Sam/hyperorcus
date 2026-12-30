$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /optimize+ /platform:x64 /target:exe /main:OrcusMonitor119.WheelCheck148 /out:OrcusWheel148.exe Protocol.cs WiredGetTransport.cs Check144.cs Recovery.cs CueGuard.cs CueSession.cs CueSessionTests.cs WheelLogic.cs WheelCheck148.cs WheelTests148.cs
if($LASTEXITCODE -ne 0){throw "build failed"}
.\OrcusWheel148.exe --test
if($LASTEXITCODE -ne 0){throw "offline test failed"}
