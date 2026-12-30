$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel86.cs,PanelCheck.cs
Build-OrcusCandidate ReadW86 ReadW76 Panel86.cs,ReadW86.cs
Build-OrcusCandidate OrcusW86Diagnostics Panel76 Panel86.cs winexe
Build-OrcusCandidate ReadR36 ReadR36 R36W86.cs
Build-OrcusCandidate CrystalR36Dual Panel29 R36W86.cs winexe
Build-OrcusCandidate Check36 Check29 R36W86.cs
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Check36.exe > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
