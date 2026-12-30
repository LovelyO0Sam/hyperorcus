$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel82.cs,PanelCheck.cs
Build-OrcusCandidate ReadW82 ReadW76 Panel82.cs,ReadW82.cs
Build-OrcusCandidate OrcusW82Diagnostics Panel76 Panel82.cs winexe
Build-OrcusCandidate Read32 Read30 R32.cs
Build-OrcusCandidate CrystalR32Phase Panel30 R32.cs,Panel32.cs winexe
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Read32.exe --selftest > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
