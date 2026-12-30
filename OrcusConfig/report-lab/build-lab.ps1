$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try {
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    $common=@('/nologo','/optimize+','/unsafe+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/main:ReportLab.LabForm')
    $src=@('report-lab\Raw.cs','report-lab\Session.cs','report-lab\LabForm.cs','report-lab\Tests.cs')
    & $csc @common '/target:exe' '/out:report-lab\ReportLabCheck.exe' @src
    if($LASTEXITCODE){throw "check build failed"}
    & .\report-lab\ReportLabCheck.exe --selftest
    if($LASTEXITCODE){throw "offline selftest failed"}
    $dir='release\ORCUS-REPORT-LAB'
    & $csc @common '/target:winexe' "/out:$dir\OrcusReportLab.exe" @src
    if($LASTEXITCODE){throw "release build failed"}
    $path=(Resolve-Path "$dir\OrcusReportLab.exe").Path
    $p=Start-Process -FilePath $path -ArgumentList '--preview-offline' -WorkingDirectory (Resolve-Path $dir).Path -WindowStyle Hidden -Wait -PassThru
    if($p.ExitCode){throw "offline preview failed"}
    Get-Item $path | Select-Object Length
    Get-FileHash $path
} finally {Pop-Location}
