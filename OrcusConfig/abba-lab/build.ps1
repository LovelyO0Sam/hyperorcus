$ErrorActionPreference='Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try{
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    $common=@('/nologo','/optimize+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/main:AbbaLab.Window')
    $src=@('abba-lab\Window.cs','abba-lab\Compare.cs','abba-lab\Tests.cs')
    & $csc @common '/target:exe' '/out:abba-lab\AbbaCheck.exe' @src
    if($LASTEXITCODE){throw 'build check'}
    & .\abba-lab\AbbaCheck.exe --selftest
    if($LASTEXITCODE){throw 'selftest'}
    $dir='release\ORCUS-ABBA-LAB'
    & $csc @common '/target:winexe' "/out:$dir\OrcusAbbaLab.exe" @src
    if($LASTEXITCODE){throw 'build release'}
    $p=Start-Process -FilePath (Resolve-Path "$dir\OrcusAbbaLab.exe").Path -WorkingDirectory (Resolve-Path $dir).Path -ArgumentList '--preview-offline' -WindowStyle Hidden -PassThru -Wait
    if($p.ExitCode){throw 'offline preview'}
    Get-FileHash "$dir\OrcusAbbaLab.exe"|select -Expand Hash
}finally{Pop-Location}
