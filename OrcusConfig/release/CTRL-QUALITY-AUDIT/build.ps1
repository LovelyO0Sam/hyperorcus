$ErrorActionPreference='Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
 $csc="$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
 & $csc /nologo /codepage:65001 /optimize+ /platform:x64 /target:exe /main:OrcusMonitor119.WheelCheck148 /out:OrcusWheelQuality.exe Protocol.cs WiredGetTransport.cs Check144.cs Recovery.cs CueGuard.cs CueSession.cs CueSessionTests.cs WheelLogic.cs WheelCheck148.cs WheelTests148.cs QualityProbe.cs
 if($LASTEXITCODE -ne 0){throw 'build failed'}
 & '.\OrcusWheelQuality.exe' --quality-test
 if($LASTEXITCODE -ne 0){throw 'quality test failed'}
 & '.\OrcusWheelQuality.exe' --test
 if($LASTEXITCODE -ne 0){throw 'regression failed'}
} finally { Pop-Location }
