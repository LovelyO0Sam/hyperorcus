$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel85.cs,PanelCheck.cs
Build-OrcusCandidate ReadW85 ReadW76 Panel85.cs,ReadW85.cs
Build-OrcusCandidate OrcusW85Diagnostics Panel76 Panel85.cs winexe
Build-OrcusCandidate ReadR35 ReadR35 R35W85.cs
Build-OrcusCandidate CrystalR35Dual Panel29 R35W85.cs winexe
Build-OrcusCandidate Check35 Check29 R35W85.cs
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Check35.exe > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
