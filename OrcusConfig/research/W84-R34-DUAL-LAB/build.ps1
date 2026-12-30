$ErrorActionPreference='Stop'
function Build-OrcusCandidate {
 param([string]$Name,[string]$Entry,[string[]]$Sources,[string]$Target='exe')
 & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /codepage:65001 /target:$Target /out:$Name.exe /main:OrcusConfig.$Entry ..\..\control-studio-w76-r29\test-output\Transport.cs $Sources
 if($LASTEXITCODE){throw $Name}
}
Build-OrcusCandidate PanelCheck PanelCheck Panel84.cs,PanelCheck.cs
Build-OrcusCandidate ReadW84 ReadW76 Panel84.cs,ReadW84.cs
Build-OrcusCandidate OrcusW84Diagnostics Panel76 Panel84.cs winexe
Build-OrcusCandidate ReadR34 ReadR34 R34W84.cs
Build-OrcusCandidate CrystalR34Dual Panel29 R34W84.cs winexe
Build-OrcusCandidate Check34 Check29 R34W84.cs
.\PanelCheck.exe > wired-tests.txt
if($LASTEXITCODE){throw 'wired'}
.\Check34.exe > receiver-tests.txt
if($LASTEXITCODE){throw 'receiver'}
