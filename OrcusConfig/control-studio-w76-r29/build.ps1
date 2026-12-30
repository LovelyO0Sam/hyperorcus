$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force test-output | Out-Null
$s=Get-Content ../control-studio-v3/OrcusTransport.cs -Raw -Encoding utf8
$s.Substring(0,$s.IndexOf('    byte[] Command('))+"`n}`n}" | Set-Content test-output/Transport.cs -Encoding utf8BOM
$csc="$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$opts='/nologo','/optimize+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll'
& $csc @opts /target:winexe /main:OrcusConfig.Panel76 /win32icon:..\..\ViperConfig4\app.ico /out:test-output\OrcusW76Diagnostics.exe Panel76.cs test-output\Transport.cs
if($LASTEXITCODE){throw "panel"}
& $csc @opts /define:EMULATE /target:exe /main:OrcusConfig.PanelCheck /out:test-output\PanelCheck.exe Panel76.cs test-output\Transport.cs PanelCheck.cs
if($LASTEXITCODE){throw "compile"}
& .\test-output\PanelCheck.exe | Tee-Object test-output/tests.txt
if($LASTEXITCODE){throw "tests"}
Start-Process -FilePath (Resolve-Path test-output/OrcusW76Diagnostics.exe) -ArgumentList '--preview-offline' -WorkingDirectory (Resolve-Path test-output) -WindowStyle Hidden -Wait


