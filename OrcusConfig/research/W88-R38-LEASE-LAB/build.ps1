$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel87.cs,PanelCheck.cs
Build-OrcusCandidate ReadW88 ReadW76 Panel87.cs,ReadW87.cs
Build-OrcusCandidate OrcusW88Diagnostics Panel76 Panel87.cs winexe
Build-OrcusCandidate ReadR38 ReadR38 R37W87.cs
Build-OrcusCandidate CrystalR38Dual Panel29 R37W87.cs winexe
Build-OrcusCandidate Check38 Check29 R37W87.cs
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Check38.exe > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}

Build-OrcusCandidate CrystalR38Bounded SafePanel R37W87.cs,BoundedLease.cs winexe
Build-OrcusCandidate ReadR38Bounded SafeCli R37W87.cs,BoundedLease.cs
Build-OrcusCandidate SafeCheck SafeCheck R37W87.cs,BoundedLease.cs,SafeCheck.cs
.\SafeCheck.exe > safety-tests.txt
if($LASTEXITCODE){throw "lease panel"}