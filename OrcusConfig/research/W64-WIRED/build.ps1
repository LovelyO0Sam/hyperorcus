$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
$gui='..\..\control-studio-w64-r27'
$src=Get-Content "$gui/Panel64.cs" -Raw
$src.Replace('var s=Decode(a,n);', 'if(a[5]==1 && a[6]==0x96 && a[8]==0x64 && BitConverter.ToUInt32(a,9)==n && a[1]==0xa3){Console.WriteLine("A3 "+DateTime.UtcNow.ToString("o")+" "+BitConverter.ToString(a,0,15));return null;}var s=Decode(a,n);') | Set-Content Audit.cs -Encoding utf8BOM
& "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /platform:x64 /target:exe /main:OrcusConfig.Wired /out:Wired.exe Wired.cs Audit.cs "$gui\test-output\Transport.cs"
if($LASTEXITCODE){throw "compile"}
