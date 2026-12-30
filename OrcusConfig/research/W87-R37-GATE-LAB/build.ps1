$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel87.cs,PanelCheck.cs
Build-OrcusCandidate ReadW87 ReadW76 Panel87.cs,ReadW87.cs
Build-OrcusCandidate OrcusW87Diagnostics Panel76 Panel87.cs winexe
Build-OrcusCandidate ReadR37 ReadR37 R37W87.cs
Build-OrcusCandidate CrystalR37Dual Panel29 R37W87.cs winexe
Build-OrcusCandidate Check37 Check29 R37W87.cs
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Check37.exe > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
