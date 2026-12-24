param([string]$Source='D:\SuperLamzu',[string]$Stock='D:\Orcus')
$ErrorActionPreference='Stop'
function Invoke-Checked($Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
Push-Location $PSScriptRoot
try {
    $fw = Join-Path $Source '.venv\Scripts\python.exe'
    Copy-Item README.md release\beta7\刷写说明.md
    Copy-Item CHANGELOG.md release\beta7\CHANGELOG.md
    Copy-Item FRAMESYNC_RESEARCH.md release\beta7\FRAMESYNC_RESEARCH.md
    Copy-Item SOFTWARE_SYNC_RESEARCH.md release\beta7\SOFTWARE_SYNC_RESEARCH.md
    Invoke-Checked "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" @('/nologo','/define:EMULATE','/out:bin\test.exe','Orcus.cs','Advanced.cs','Timings.cs','ProtocolTest.cs','WiredProtocol.cs')
    Invoke-Checked $fw @('verify_release.py',$Source)
    Invoke-Checked $fw @('registers.py')
    & .\build-gui.ps1
    Invoke-Checked "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" @('/nologo','/warn:4','/main:GuiCheck','/define:EMULATE','/platform:x64','/target:exe','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/out:bin\gui_regress.exe','..\ViperConfig4\UiTheme.cs','..\ViperConfig4\UiControls.cs','Orcus.cs','Advanced.cs','Timings.cs','WiredProtocol.cs','MainForm.cs','Tuning.cs','WiredPage.cs','FinePage.cs','GuiRegression.cs')
    Invoke-Checked (Resolve-Path bin\gui_regress.exe).Path @()
    $gui = Start-Process -FilePath (Resolve-Path release\beta7\OrcusConfig7.exe).Path -ArgumentList '--preview-offline' -WorkingDirectory (Resolve-Path bin).Path -WindowStyle Hidden -Wait -PassThru
    if ($gui.ExitCode -ne 0) { throw 'GUI preview failed' }
    Copy-Item "$Source\LICENSE" release\beta7\SuperLamzu-LICENSE.txt
    Copy-Item "$Source\NOTICE.md" release\beta7\SuperLamzu-NOTICE.md
    $files = Get-ChildItem release\beta7 -File | Where-Object { $_.Name -like '*-ZERO-beta7.exe' -or $_.Name -in @('OrcusConfig7.exe','Orcus-registers.csv','Orcus-startup.csv','installers.json','刷写说明.md','CHANGELOG.md','FRAMESYNC_RESEARCH.md','SOFTWARE_SYNC_RESEARCH.md','SuperLamzu-LICENSE.txt','SuperLamzu-NOTICE.md') }
    Compress-Archive -LiteralPath $files.FullName -DestinationPath release\beta7\OrcusConfig7-beta7.zip -Force
} finally { Pop-Location }
