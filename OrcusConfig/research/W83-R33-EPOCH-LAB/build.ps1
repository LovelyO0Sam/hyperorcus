$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel83.cs,PanelCheck.cs
Build-OrcusCandidate ReadW83 ReadW76 Panel83.cs,ReadW83.cs
Build-OrcusCandidate OrcusW83Diagnostics Panel76 Panel83.cs winexe
Build-OrcusCandidate Read33 Read30 R33.cs
Build-OrcusCandidate CrystalR33Phase Panel30 R33.cs,Panel33.cs winexe
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Read33.exe --selftest > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
